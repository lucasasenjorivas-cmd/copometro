#!/usr/bin/env python3
"""Instalación única: descarga la voz (Kokoro, ~120 MB) y el navegador de render. Uso: python setup.py"""
import os, sys, subprocess, shutil, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "modelos"); os.makedirs(M, exist_ok=True)
BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
for src, dst in [("kokoro-v1.0.int8.onnx", "kokoro.onnx"), ("voices-v1.0.bin", "voces.bin")]:
    p = os.path.join(M, dst)
    if os.path.exists(p) and os.path.getsize(p) > 1_000_000: print("ya está:", dst); continue
    print("descargando", dst, "..."); urllib.request.urlretrieve(BASE + src, p)
import tarfile
if not os.path.exists(os.path.join(M, "es_ES-davefx-medium.onnx")):
    print("descargando voz de España (~65 MB) ...")
    t = os.path.join(M, "es.tar.bz2"); urllib.request.urlretrieve("https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-es_ES-davefx-medium.tar.bz2", t)
    with tarfile.open(t) as tf:
        for m in tf.getmembers():
            if m.name.endswith(("es_ES-davefx-medium.onnx", "es_ES-davefx-medium.onnx.json")):
                m.name = os.path.basename(m.name); tf.extract(m, M)
    os.remove(t)
subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "-r", os.path.join(HERE, "requirements.txt")])
subprocess.call([sys.executable, "-m", "playwright", "install", "chromium"])
print("ffmpeg:", shutil.which("ffmpeg") or "NO ENCONTRADO -> instálalo (Windows: winget install Gyan.FFmpeg | Mac: brew install ffmpeg)")
print("Listo.")
