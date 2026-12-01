#!/usr/bin/env python3
"""Fábrica de shorts v2: spec.json -> mp4. Voz (España/Latino) + fondo de vídeo/imagen reales por escena + subtítulos + música."""
from pathlib import Path
import json, sys, os, subprocess, asyncio, hashlib, shutil, tarfile, urllib.request, urllib.parse
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__)); MODEL = os.environ.get("KOKORO_DIR", os.path.join(HERE, "modelos"))
MEDIOS = os.path.join(HERE, "medios"); SPEC_ESTILO = ""; FPS = 30; W, H = 1080, 1920

# ---------- VOZ ----------
class VozES:  # Piper es_ES davefx (acento de España)
    def __init__(s):
        import onnxruntime as ort, espeakng_loader
        from phonemizer.backend.espeak.wrapper import EspeakWrapper
        from phonemizer.backend import EspeakBackend
        EspeakWrapper.set_library(espeakng_loader.get_library_path()); EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
        d = os.path.join(MODEL, "es_ES-davefx-medium"); s.cfg = json.load(open(d+".onnx.json")); s.m = s.cfg["phoneme_id_map"]
        s.be = EspeakBackend("es", preserve_punctuation=True, with_stress=True); s.sess = ort.InferenceSession(d+".onnx")
    def decir(s, txt, vel=1.0):
        ids = list(s.m["^"])
        for c in s.be.phonemize([txt], strip=True)[0]:
            if c in s.m: ids += s.m[c] + s.m["_"]
        ids += s.m["$"]; i = s.cfg["inference"]
        o = s.sess.run(None, {"input": np.array([ids], dtype=np.int64), "input_lengths": np.array([len(ids)], dtype=np.int64),
            "scales": np.array([i["noise_scale"], i["length_scale"]/vel, i["noise_w"]], dtype=np.float32)})[0]
        return o.squeeze().astype(np.float32), s.cfg["audio"]["sample_rate"]

class VozKokoro:  # acento latino
    def __init__(s, voz):
        from kokoro_onnx import Kokoro
        s.k = Kokoro(os.path.join(MODEL, "kokoro.onnx"), os.path.join(MODEL, "voces.bin")); s.voz = voz
    def decir(s, txt, vel=1.0):
        a, sr = s.k.create(txt, voice=s.voz, speed=vel, lang="es"); return a, sr

def motor_voz(nombre):
    return VozKokoro(nombre) if nombre.startswith(("ef_", "em_")) else VozES()

def resample(a, sr, to):
    if sr == to: return a
    n = int(len(a)*to/sr); return np.interp(np.linspace(0, len(a)-1, n), np.arange(len(a)), a).astype(np.float32)

# ---------- MÚSICA ----------
def musica(dur, sr=24000):
    t = np.arange(int(dur*sr))/sr; ac = [(110,138.6,164.8),(87.3,110,130.8),(98,123.5,146.8),(110,138.6,164.8)]; y = np.zeros_like(t); L = dur/len(ac)
    for i, f in enumerate(ac):
        m = ((t >= i*L) & (t < (i+1)*L if i < len(ac)-1 else t >= i*L)).astype(float); env = np.minimum(1, (t % L)/1.5)
        for k in f: y += m*env*(np.sin(2*np.pi*k*t)+0.3*np.sin(2*np.pi*2*k*t))*0.12
    kick = np.zeros_like(t)
    for b in np.arange(0, dur, 60/84):
        i0 = int(b*sr); n = min(int(.25*sr), len(t)-i0)
        if n > 0: x = np.arange(n)/sr; kick[i0:i0+n] += np.sin(2*np.pi*(55+90*np.exp(-x*30))*x)*np.exp(-x*14)*0.3
    y = y+kick; return (y/np.max(np.abs(y))*0.6).astype(np.float32), sr

# ---------- MEDIOS ----------
def pexels(consulta):
    key = os.environ.get("PEXELS_API_KEY")
    if not key: return None
    cache = os.path.join(MEDIOS, "cache"); os.makedirs(cache, exist_ok=True)
    out = os.path.join(cache, hashlib.md5(consulta.encode()).hexdigest()+".mp4")
    if os.path.exists(out): return out
    try:
        u = "https://api.pexels.com/v1/videos/search?"+urllib.parse.urlencode({"query": consulta, "orientation": "portrait", "per_page": 8})
        r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"Authorization": key, "User-Agent": "fabrica"}), timeout=30))
        for v in r.get("videos", []):
            fs = sorted([f for f in v["video_files"] if f.get("height") and f["height"] >= f.get("width", 0) and f["height"] >= 1280 and f.get("file_type") == "video/mp4"], key=lambda f: f["height"])
            if fs: urllib.request.urlretrieve(fs[0]["link"], out); return out
    except Exception as e: print("pexels falló:", consulta, e)
    return None

def fal_imagen(prompt, estilo=""):
    key = os.environ.get("FAL_KEY")
    if not key or not prompt: return None
    full = (prompt+". "+estilo).strip(); cache = os.path.join(MEDIOS, "cache"); os.makedirs(cache, exist_ok=True)
    out = os.path.join(cache, "fal_"+hashlib.md5(full.encode()).hexdigest()+".jpg")
    if os.path.exists(out): return out
    try:
        body = json.dumps({"prompt": full, "image_size": {"width": 864, "height": 1536}, "num_images": 1, "enable_safety_checker": True}).encode()
        base = os.environ.get("FAL_BASE", "https://fal.run"); modelo = os.environ.get("FAL_MODELO", "fal-ai/flux/schnell")
        r = json.load(urllib.request.urlopen(urllib.request.Request(f"{base}/{modelo}", data=body, headers={"Authorization": "Key "+key, "Content-Type": "application/json"}), timeout=120))
        urllib.request.urlretrieve(r["images"][0]["url"], out); return out
    except Exception as e: print("fal falló:", e)
    return None

def fal_video(img, prompt, dur):
    """Anima una imagen con Wan 2.2 (image-to-video, 480p vertical). ~5 s por clip."""
    key = os.environ.get("FAL_KEY")
    if not key or not img or not prompt: return None
    import base64
    frames = max(49, min(97, int(dur*16)+8)); modelo = os.environ.get("FAL_MODELO_VIDEO", "fal-ai/wan/v2.2-a14b/image-to-video")
    h = hashlib.md5((open(img, "rb").read().hex()[:4000]+prompt+modelo+str(frames)).encode()).hexdigest()
    cache = os.path.join(MEDIOS, "cache"); os.makedirs(cache, exist_ok=True); out = os.path.join(cache, "vid_"+h+".mp4")
    if os.path.exists(out): return out
    try:
        small = os.path.join(cache, "in_"+h+".jpg")
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", img, "-vf", "scale=576:-2", small])
        uri = "data:image/jpeg;base64,"+base64.b64encode(open(small, "rb").read()).decode()
        body = json.dumps({"image_url": uri, "prompt": prompt, "resolution": "480p", "aspect_ratio": "9:16", "num_frames": frames, "frames_per_second": 16}).encode()
        base = os.environ.get("FAL_BASE", "https://fal.run")
        r = json.load(urllib.request.urlopen(urllib.request.Request(f"{base}/{modelo}", data=body, headers={"Authorization": "Key "+key, "Content-Type": "application/json"}), timeout=500))
        urllib.request.urlretrieve(r["video"]["url"], out); return out
    except Exception as e: print("video fal falló:", e)
    return None

def resolver_medio(sc, dur=5.0):
    m = sc.get("medio")
    if m:
        for p in (m, os.path.join(MEDIOS, m), os.path.join(HERE, m)):
            if os.path.exists(p): return p
        print("medio no encontrado:", m)
    if sc.get("imagen_ia"):
        r = fal_imagen(sc["imagen_ia"], SPEC_ESTILO)
        if r and sc.get("animar"):
            v = fal_video(r, sc["animar"], dur)
            if v: return v
        if r: return r
    if sc.get("buscar"): return pexels(sc["buscar"])
    return None

def segmento(sc, med, dur, out):
    n = int(dur*FPS)+1; base = ["ffmpeg", "-y", "-loglevel", "error"]
    cover = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    if med and med.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
        vf = f"scale=1296:2304:force_original_aspect_ratio=increase,crop=1296:2304,zoompan=z='1+0.15*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}"
        cmd = base+["-i", med, "-vf", vf, "-frames:v", str(n)]
    elif med:
        pp = med[:-4]+"_pp.mp4"
        if not os.path.exists(pp):
            subprocess.check_call(base+["-i", med, "-an", "-filter_complex", "[0:v]split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1[o]", "-map", "[o]", "-c:v", "libx264", "-pix_fmt", "yuv420p", pp])
        cmd = base+["-stream_loop", "-1", "-i", pp, "-t", f"{dur:.3f}", "-an", "-vf", f"{cover},fps={FPS}"]
    else:
        cmd = base+["-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={FPS}", "-t", f"{dur:.3f}"]
    subprocess.check_call(cmd+["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out])

# ---------- RENDER ----------
async def main(spec_path, out):
    from playwright.async_api import async_playwright
    global SPEC_ESTILO
    spec = json.load(open(spec_path)); SPEC_ESTILO = spec.get("estilo", ""); work = os.path.join(os.path.dirname(os.path.abspath(out)), "_work"); os.makedirs(work, exist_ok=True)
    voz = motor_voz(spec.get("voz", "es-ES")); SR = 24000; audio, scenes, t0 = [], [], 0.0
    for sc in spec["escenas"]:
        a, sr = voz.decir(sc["voz"], spec.get("velocidad", 1.0)); a = resample(a, sr, SR)
        a = np.concatenate([a, np.zeros(int(.4*SR), dtype=np.float32)]); audio.append(a); d = len(a)/SR
        scenes.append({**sc, "start": t0, "end": t0+d, "tiene_medio": False}); t0 += d
    total = t0; vz = np.concatenate(audio); sf.write(f"{work}/voz.wav", vz, SR)
    nf = int(total*FPS)+2; w = int(SR/FPS); rms = np.array([np.sqrt(np.mean(vz[max(0,i*w-w//2):i*w+w//2]**2)+1e-12) if i*w < len(vz) else 0 for i in range(nf)])
    rms = rms/(np.percentile(rms, 95)+1e-9); env = np.clip(rms, 0, 1); env = [float(x) for x in np.convolve(env, [0.25, 0.5, 0.25], mode="same")]
    mus, ms = musica(total+1); sf.write(f"{work}/mus.wav", mus, ms)
    segs = []
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=5) as ex: meds = list(ex.map(lambda sc: resolver_medio(sc, sc["end"]-sc["start"]), scenes))
    for i, sc in enumerate(scenes):
        med = meds[i]; sc["tiene_medio"] = bool(med); print(f"escena {i+1}: {'medio ' + os.path.basename(med) if med else 'sin medio (fondo animado)'}")
        p = f"{work}/seg{i}.mp4"; segmento(sc, med, sc["end"]-sc["start"], p); segs.append(p)
    open(f"{work}/lista.txt", "w").write("".join(f"file '{Path(s).as_posix()}'\n" for s in segs))
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{work}/lista.txt", "-c", "copy", f"{work}/bg.mp4"])
    print(f"duración: {total:.1f}s")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{work}/bg.mp4", "-thread_queue_size", "1024", "-framerate", str(FPS), "-f", "image2pipe", "-c:v", "png", "-i", "-",
        "-i", f"{work}/voz.wav", "-i", f"{work}/mus.wav",
        "-filter_complex", "[0:v][1:v]overlay=shortest=1,format=yuv420p[v];[3:a]volume=0.22[m];[2:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14[a]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
    async with async_playwright() as p:
        b = await p.chromium.launch(**({"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}), args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": W, "height": H}); await pg.goto(Path(HERE, "plantilla.html").as_uri()); await pg.evaluate("s=>init(s)", scenes); await pg.evaluate("e=>initEnv(e)", env)
        n = int(total*FPS)
        for f in range(n):
            await pg.evaluate("t=>setT(t)", f/FPS); ff.stdin.write(await pg.screenshot(type="png", omit_background=True))
            if f % 150 == 0: print(f"frame {f}/{n}", flush=True)
        await b.close()
    ff.stdin.close(); ff.wait(); shutil.rmtree(work, ignore_errors=True); print("listo:", out)

if __name__ == "__main__": asyncio.run(main(sys.argv[1], sys.argv[2]))
