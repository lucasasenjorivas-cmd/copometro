#!/usr/bin/env python3
"""Fábrica de shorts: spec.json -> short.mp4 (guion+voz Kokoro + escenas HTML + música sintética + ffmpeg)."""
from pathlib import Path
import json, sys, os, subprocess, wave, math, struct, asyncio
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get("KOKORO_DIR", os.path.join(HERE, "modelos"))
FPS = 30

def musica(dur, sr=24000):
    t = np.arange(int(dur*sr))/sr
    acordes = [(110,138.6,164.8),(87.3,110,130.8),(98,123.5,146.8),(110,138.6,164.8)]
    y = np.zeros_like(t)
    for i,f in enumerate(acordes):
        m = ((t//(dur/len(acordes))) == i).astype(float) if i < len(acordes)-1 else (t >= i*dur/len(acordes)).astype(float)
        env = np.minimum(1, np.minimum((t % (dur/len(acordes)))/1.5, 1))
        for k in f: y += m*env*(np.sin(2*np.pi*k*t)+0.3*np.sin(2*np.pi*2*k*t))*0.12
    y *= 0.5+0.5*np.sin(2*np.pi*t/(60/84*4))**2*0.4+0.5  # pulso suave
    kick = np.zeros_like(t)
    for b in np.arange(0,dur,60/84):
        i0=int(b*sr); n=min(int(.25*sr),len(t)-i0)
        if n>0: kick[i0:i0+n]+=np.sin(2*np.pi*(55+90*np.exp(-np.arange(n)/sr*30))*np.arange(n)/sr)*np.exp(-np.arange(n)/sr*14)*0.5
    y = y+kick*0.6
    return (y/np.max(np.abs(y))*0.6).astype(np.float32), sr

async def main(spec_path, out):
    spec = json.load(open(spec_path)); work = os.path.join(os.path.dirname(os.path.abspath(out)), "_work"); os.makedirs(work, exist_ok=True)
    k = Kokoro(os.path.join(MODEL,"kokoro.onnx"), os.path.join(MODEL,"voces.bin"))
    audio, scenes, t0, sr0 = [], [], 0.0, None
    for sc in spec["escenas"]:
        s, sr = k.create(sc["voz"], voice=spec.get("voz","ef_dora"), speed=spec.get("velocidad",1.05), lang="es"); sr0 = sr
        pad = np.zeros(int(.4*sr), dtype=s.dtype); s = np.concatenate([s, pad]); audio.append(s)
        d = len(s)/sr; scenes.append({**sc, "start": t0, "end": t0+d}); t0 += d
    voz = np.concatenate(audio); sf.write(f"{work}/voz.wav", voz, sr0)
    mus, msr = musica(t0+1); sf.write(f"{work}/mus.wav", mus, msr)
    total = t0; print(f"duración: {total:.1f}s")
    ff = subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","image2pipe","-framerate",str(FPS),"-c:v","mjpeg","-i","-",
        "-i",f"{work}/voz.wav","-i",f"{work}/mus.wav",
        "-filter_complex","[2:a]volume=0.22[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14[a]",
        "-map","0:v","-map","[a]","-c:v","libx264","-preset","fast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest",out], stdin=subprocess.PIPE)
    async with async_playwright() as p:
        b = await p.chromium.launch(**({"executable_path":os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}), args=["--no-sandbox"]); pg = await b.new_page(viewport={"width":1080,"height":1920})
        await pg.goto(Path(HERE,"plantilla.html").as_uri()); await pg.evaluate("s=>init(s)", scenes)
        n = int(total*FPS)
        for f in range(n):
            await pg.evaluate("t=>setT(t)", f/FPS)
            ff.stdin.write(await pg.screenshot(type="jpeg", quality=88))
            if f%150==0: print(f"frame {f}/{n}", flush=True)
        await b.close()
    ff.stdin.close(); ff.wait(); import shutil; shutil.rmtree(work, ignore_errors=True); print("listo:", out)

if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
