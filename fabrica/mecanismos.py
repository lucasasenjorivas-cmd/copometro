#!/usr/bin/env python3
"""Mecanismos animados en 3D (sin voz): spec.json -> mp4 con música y sonido de engranajes. Uso: python mecanismos.py spec.json salida.mp4 [--stills]"""
import sys, os, json, asyncio, subprocess, numpy as np, soundfile as sf
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fabrica as F
FPS = 30
def audio(dur, sr=24000, clicks=()):
    n = int(dur*sr); t = np.arange(n)/sr
    mus, _ = F.sintetizar(dur+1, [0.0]*int((dur+1)*FPS+2), [], sr); y = mus[:n]*0.35
    y = y + 0.05*np.sin(2*np.pi*110*t)*(0.7+0.3*np.sin(2*np.pi*0.3*t))
    rng = np.random.default_rng(1)
    for rate, amp in clicks:                       # clics de dientes (por segundo)
        for k in np.arange(0, dur, 1/rate):
            i0 = int(k*sr); m = min(int(0.012*sr), n-i0)
            if m > 0: y[i0:i0+m] += (rng.standard_normal(m)*amp*np.exp(-np.arange(m)/sr*500)).astype(np.float32)
    return np.tanh(1.2*y).astype(np.float32), sr
async def main(spec_path, out, stills):
    from playwright.async_api import async_playwright
    spec = json.load(open(spec_path)); dur = spec.get("dur", 14); work = os.path.join(os.path.dirname(os.path.abspath(out)), "_work"); os.makedirs(work, exist_ok=True)
    a, sr = audio(dur, clicks=spec.get("clicks", [])); sf.write(f"{work}/aud.wav", a, sr)
    args = ["--no-sandbox"] + (["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] if not os.environ.get("FABRICA_GPU") else [])
    async with async_playwright() as p:
        b = await p.chromium.launch(**({"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}), args=args)
        pg = await b.new_page(viewport={"width": 1080, "height": 1920}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(Path(HERE, "plantilla_mecanismo.html").as_uri()); await pg.evaluate("s=>init(s)", spec); await pg.wait_for_timeout(300)
        if stills:
            for t in stills:
                await pg.evaluate(f"setT({t})"); await pg.screenshot(path=f"{work}/still_{t}.png")
            print("stills", stills, "errores:", errs); await b.close(); return
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-thread_queue_size", "1024", "-framerate", str(FPS), "-f", "image2pipe", "-c:v", "mjpeg", "-i", "-", "-i", f"{work}/aud.wav",
            "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
        for f in range(int(dur*FPS)):
            await pg.evaluate("t=>setT(t)", f/FPS); ff.stdin.write(await pg.screenshot(type="jpeg", quality=90))
            if f % 90 == 0: print("frame", f, flush=True)
        await b.close(); ff.stdin.close(); ff.wait(); print("listo:", out, "errores:", errs)
if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2], [2.0, 9.0] if "--stills" in sys.argv else None))
