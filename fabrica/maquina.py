#!/usr/bin/env python3
"""Capítulos de 'La máquina de canicas que toca una canción'. Uso: python maquina.py spec.json salida.mp4 [--stills t1,t2,...]"""
import sys, os, json, asyncio, subprocess, numpy as np, soundfile as sf
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fabrica as F
FPS = 30
def audio(dur, ch, events, sr=24000):
    n = int(dur*sr); t = np.arange(n)/sr; rng = np.random.default_rng(5)
    mus, _ = F.sintetizar(dur+1, [0.0]*int((dur+1)*FPS+2), [], sr); y = mus[:n]*0.22
    y += 0.035*np.sin(2*np.pi*72*t)*(0.7+0.3*np.sin(2*np.pi*0.25*t))
    teeth = 7.2/(2*np.pi)*20                                   # dientes por segundo del primer engranaje
    for k in np.arange(0, dur, 1/teeth):
        i0 = int(k*sr); m = min(int(0.008*sr), n-i0)
        if m > 0: y[i0:i0+m] += (rng.standard_normal(m)*0.09*np.exp(-np.arange(m)/sr*600)).astype(np.float32)
    def ping(f, a, d):
        x = np.arange(int(d*sr))/sr; return (np.sin(2*np.pi*f*x)*np.exp(-x*(5/d))*a).astype(np.float32)
    for te, kind, p in events:
        i0 = int(te*sr)
        if kind == 'click': w = ping(1500+p*180, 0.20, 0.25)+rng.standard_normal(int(0.25*sr)).astype(np.float32)*0.05*np.exp(-np.arange(int(0.25*sr))/sr*400)
        elif kind == 'pick': w = ping(900, 0.10, 0.08)
        elif kind == 'gate': w = ping(420, 0.18, 0.12)+rng.standard_normal(int(0.12*sr)).astype(np.float32)*0.06*np.exp(-np.arange(int(0.12*sr))/sr*300)
        elif kind == 'note':
            f0 = [523.25, 587.33, 659.25, 698.46, 783.99, 880.0][int(p) % 6]
            w = ping(f0, 0.20, 1.2); w[:int(.6*sr)] += ping(f0*2.76, 0.07, 0.6); w[:int(.3*sr)] += ping(f0*5.4, 0.03, 0.3)
        elif kind == 'kick':
            x = np.arange(int(0.3*sr))/sr; w = (np.sin(2*np.pi*(150*np.exp(-x*18)+45)*x)*np.exp(-x*12)*0.55).astype(np.float32)
        else: w = ping(260, 0.28, 0.35)
        m = min(len(w), n-i0)
        if m > 0: y[i0:i0+m] += w[:m]
    return np.tanh(1.2*y).astype(np.float32), sr
async def main(spec_path, out, stills):
    from playwright.async_api import async_playwright
    spec = json.load(open(spec_path)); dur = spec.get("dur", 16); work = os.path.join(os.path.dirname(os.path.abspath(out)), "_work"); os.makedirs(work, exist_ok=True)
    args = ["--no-sandbox"] + (["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] if not os.environ.get("FABRICA_GPU") else [])
    async with async_playwright() as p:
        b = await p.chromium.launch(**({"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}), args=args)
        pg = await b.new_page(viewport={"width": 1080, "height": 1920}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.goto(Path(HERE, "plantilla_maquina.html").as_uri()); await pg.evaluate("s=>init(s)", spec); await pg.wait_for_timeout(300)
        if stills:
            for t in stills:
                await pg.evaluate(f"setT({t})"); await pg.screenshot(path=f"{work}/still_{t}.png")
            print("stills", stills, "errores:", errs[:3]); await b.close(); return
        ev = await pg.evaluate(f"audioEvents({dur})"); a, sr = audio(dur, spec.get("chapter", 1), ev); sf.write(f"{work}/aud.wav", a, sr); print("eventos de audio:", len(ev))
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-thread_queue_size", "1024", "-framerate", str(FPS), "-f", "image2pipe", "-c:v", "mjpeg", "-i", "-", "-i", f"{work}/aud.wav",
            "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
        for f in range(int(dur*FPS)):
            await pg.evaluate("t=>setT(t)", f/FPS); ff.stdin.write(await pg.screenshot(type="jpeg", quality=90))
            if f % 90 == 0: print("frame", f, flush=True)
        await b.close(); ff.stdin.close(); ff.wait(); print("listo:", out, "errores:", errs[:3])
if __name__ == "__main__":
    st = None
    if "--stills" in sys.argv: st = [float(x) for x in sys.argv[sys.argv.index("--stills")+1].split(",")]
    asyncio.run(main(sys.argv[1], sys.argv[2], st))
