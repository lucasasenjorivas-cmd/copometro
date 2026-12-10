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

class VozEleven:  # ElevenLabs multilingual v2 vía fal (voz natural)
    def __init__(s, nombre): s.n = nombre
    def decir(s, txt, vel=1.0):
        key = os.environ.get("FAL_KEY"); cache = os.path.join(MEDIOS, "cache"); os.makedirs(cache, exist_ok=True)
        mp3 = os.path.join(cache, "voz_"+hashlib.md5((s.n+txt+str(vel)).encode()).hexdigest()+".mp3")
        if not os.path.exists(mp3):
            if not key: raise RuntimeError("Falta FAL_KEY para la voz ElevenLabs")
            body = json.dumps({"text": txt, "voice": s.n, "stability": 0.45, "similarity_boost": 0.8, "style": 0.25, "speed": min(1.2, max(0.7, vel)), "language_code": "es"}).encode()
            base = os.environ.get("FAL_BASE", "https://fal.run")
            for intento in range(4):
                try:
                    r = json.load(urllib.request.urlopen(urllib.request.Request(f"{base}/fal-ai/elevenlabs/tts/multilingual-v2", data=body, headers={"Authorization": "Key "+key, "Content-Type": "application/json"}), timeout=120))
                    urllib.request.urlretrieve(r["audio"]["url"], mp3); break
                except Exception as e:
                    print("voz: reintento", intento+1, e); import time; time.sleep(3*(intento+1))
                    if intento == 3: raise
        raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", mp3, "-f", "f32le", "-ar", "24000", "-ac", "1", "-"])
        a = np.frombuffer(raw, dtype=np.float32).copy(); idx = np.where(np.abs(a) > 0.01)[0]
        if len(idx): a = a[max(0, idx[0]-1500): idx[-1]+2500]
        return a, 24000

def motor_voz(nombre):
    if nombre.startswith("eleven:"): return VozEleven(nombre.split(":", 1)[1])
    return VozKokoro(nombre) if nombre.startswith(("ef_", "em_")) else VozES()

def resample(a, sr, to):
    if sr == to: return a
    n = int(len(a)*to/sr); return np.interp(np.linspace(0, len(a)-1, n), np.arange(len(a)), a).astype(np.float32)

# ---------- MÚSICA Y SFX ----------
def whoosh(sr, dur=0.38):
    m = int(dur*sr); rng = np.random.default_rng(3); x = rng.standard_normal(m).astype(np.float32); y = np.zeros(m, dtype=np.float32); p = 0.0
    for i in range(m):
        u = i/m; al = 0.02+0.38*np.sin(np.pi*u)**1.5; p += al*(x[i]-p); y[i] = p
    return y*np.sin(np.pi*np.arange(m)/m)**2*3.2
def pop(sr, f0=700, dur=0.14):
    x = np.arange(int(dur*sr))/sr; return (np.sin(2*np.pi*f0*(1+0.9*np.exp(-x*45))*x)*np.exp(-x*32)).astype(np.float32)
def ding(sr):
    x = np.arange(int(.6*sr))/sr; return ((np.sin(2*np.pi*988*x)+0.5*np.sin(2*np.pi*1480*x))*np.exp(-x*6)*0.8).astype(np.float32)
def ping(sr):
    x = np.arange(int(1.4*sr))/sr; return (np.sin(2*np.pi*1180*x)*np.exp(-x*3.2)*0.7).astype(np.float32)
def boom(sr):
    x = np.arange(int(1.6*sr))/sr; return (np.sin(2*np.pi*(48+30*np.exp(-x*6))*x)*np.exp(-x*2.2)*1.3).astype(np.float32)
def sfx_events(scenes):
    ev = []
    for i, sc in enumerate(scenes):
        t0 = sc["start"]
        for off, kind in sc.get("sfx", []): ev.append((t0+off, kind, 0))
        if i > 0 and not sc.get("sin_whoosh"): ev.append((t0-0.2, "whoosh", 0))
        e = sc.get("extra")
        if e == "diez": ev += [(t0+0.7+n*0.26, "pop", 520+n*55) for n in range(10)]
        elif e == "gancho": ev.append((t0+0.05, "pop", 800))
        elif e == "hoja": ev += [(t0+1+k*0.5, "pop", 380) for k in range(3)]
        elif e == "cliente": ev += [(t0+0.25, "pop", 640), (t0+0.75, "pop", 760), (t0+2.25, "ding", 0)]
        elif e == "guardar": ev += [(t0+0.05, "pop", 700), (t0+0.2, "pop", 900)]
    return ev
def sintetizar(dur, env, scenes, sr=24000):
    n = int(dur*sr); t = np.arange(n)/sr; beat = 60/84; bar = beat*4; y = np.zeros(n, dtype=np.float32)
    prog = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (130.8, 164.8, 196.0), (196.0, 246.9, 293.7)]
    for bi in range(int(dur/bar)+2):
        a = int(bi*bar*sr); b = min(n, int((bi+1)*bar*sr))
        if a >= n: break
        ch = prog[bi % 4]; tt = t[a:b]-bi*bar; ev_ = np.minimum(1, tt/0.6)*np.minimum(1, (bar-tt)/0.5)
        for f in ch: y[a:b] += ((0.07*np.sin(2*np.pi*f*0.5*tt)+0.05*np.sin(2*np.pi*f*tt+0.3*np.sin(2*np.pi*0.2*tt)))*ev_).astype(np.float32)
        for j in range(8):
            i0 = int((bi*bar+j*beat/2)*sr)
            if i0 >= n: break
            m = min(int(.5*sr), n-i0); x = np.arange(m)/sr; y[i0:i0+m] += (0.09*np.sin(2*np.pi*ch[j % 3]*2*x)*np.exp(-x*7)).astype(np.float32)
        for j in range(4):
            i0 = int((bi*bar+j*beat+beat/2)*sr)
            if i0 >= n: break
            m = min(int(.04*sr), n-i0); y[i0:i0+m] += (np.random.default_rng(j).standard_normal(m)*0.012*np.exp(-np.arange(m)/sr*90)).astype(np.float32)
    y = y/(np.max(np.abs(y))+1e-9)*0.6
    ev = np.interp(t, np.arange(len(env))/FPS, env); duck = 1-0.6*np.clip(ev*1.3, 0, 1); duck = np.convolve(duck, np.ones(int(.08*sr))/int(.08*sr), mode="same"); y *= duck.astype(np.float32)
    for (ts, kind, p) in sfx_events(scenes):
        w = whoosh(sr) if kind == "whoosh" else ding(sr) if kind == "ding" else ping(sr) if kind == "ping" else boom(sr) if kind == "boom" else pop(sr, p)*0.9
        i0 = max(0, int(ts*sr)); m = min(len(w), n-i0)
        if m > 0: y[i0:i0+m] += w[:m]
    return np.tanh(1.1*y).astype(np.float32), sr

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

def segmento(sc, med, dur, out, desenfocar=False):
    n = int(dur*FPS)+1; base = ["ffmpeg", "-y", "-loglevel", "error"]
    cover = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    if med and med.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
        kb = sc.get("_i", 0) % 3
        zx = {0: "z='1+0.15*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'", 1: "z='1.15-0.15*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'", 2: "z='1.12':x='(iw-iw/zoom)*on/{n}':y='ih/2-(ih/zoom/2)'"}[kb].format(n=n)
        vf = f"scale=1296:2304:force_original_aspect_ratio=increase,crop=1296:2304,zoompan={zx}:d={n}:s={W}x{H}:fps={FPS}"
        cmd = base+["-i", med, "-vf", vf, "-frames:v", str(n)]
    elif med:
        pp = med[:-4]+"_pp.mp4"
        if not os.path.exists(pp):
            subprocess.check_call(base+["-i", med, "-an", "-filter_complex", "[0:v]split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1[o]", "-map", "[o]", "-c:v", "libx264", "-pix_fmt", "yuv420p", pp])
        cmd = base+["-stream_loop", "-1", "-i", pp, "-t", f"{dur:.3f}", "-an", "-vf", f"{cover},fps={FPS}"]
    else:
        cmd = base+["-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={FPS}", "-t", f"{dur:.3f}"]
    if desenfocar and med:
        i = cmd.index("-vf"); cmd[i+1] += ",gblur=sigma=2.2"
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
    for sc in scenes:
        f0, f1 = int(sc["start"]*FPS), min(len(env)-1, int(sc["end"]*FPS)); v = [f for f in range(f0, f1+1) if env[f] > 0.1]
        if v: sc["hab_ini"] = max(sc["start"], v[0]/FPS-0.03); sc["hab_fin"] = min(sc["end"], v[-1]/FPS+0.08)
    mus, ms = sintetizar(total+1, env, scenes); sf.write(f"{work}/mus.wav", mus, ms)
    segs = []
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=5) as ex: meds = list(ex.map(lambda sc: resolver_medio(sc, sc["end"]-sc["start"]), scenes))
    for i, sc in enumerate(scenes):
        med = meds[i]; sc['_i'] = i; sc["tiene_medio"] = bool(med); print(f"escena {i+1}: {'medio ' + os.path.basename(med) if med else 'sin medio (fondo animado)'}")
        p = f"{work}/seg{i}.mp4"; segmento(sc, med, sc["end"]-sc["start"], p, bool(sc.get("pose"))); segs.append(p)
    open(f"{work}/lista.txt", "w").write("".join(f"file '{Path(s).as_posix()}'\n" for s in segs))
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{work}/lista.txt", "-c", "copy", f"{work}/bg.mp4"])
    print(f"duración: {total:.1f}s")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{work}/bg.mp4", "-thread_queue_size", "1024", "-framerate", str(FPS), "-f", "image2pipe", "-c:v", "png", "-i", "-",
        "-i", f"{work}/voz.wav", "-i", f"{work}/mus.wav",
        "-filter_complex", "[0:v][1:v]overlay=shortest=1,format=yuv420p[v];[3:a]volume=0.22[m];[2:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14[a]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
    async with async_playwright() as p:
        args = ["--no-sandbox"] + (["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] if spec.get("webgl") and not os.environ.get("FABRICA_GPU") else [])
        b = await p.chromium.launch(**({"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}), args=args)
        pg = await b.new_page(viewport={"width": W, "height": H}); await pg.goto(Path(HERE, f"plantilla{'_'+spec['plantilla'] if spec.get('plantilla') else ''}.html").as_uri()); await pg.evaluate("s=>init(s)", scenes); await pg.evaluate("e=>initEnv(e)", env)
        n = int(total*FPS)
        for f in range(n):
            await pg.evaluate("t=>setT(t)", f/FPS); ff.stdin.write(await pg.screenshot(type="png", omit_background=True))
            if f % 150 == 0: print(f"frame {f}/{n}", flush=True)
        await b.close()
    ff.stdin.close(); ff.wait(); shutil.rmtree(work, ignore_errors=True); print("listo:", out)

if __name__ == "__main__": asyncio.run(main(sys.argv[1], sys.argv[2]))
