#!/usr/bin/env python3
"""Instalación única: descarga la voz (Kokoro, ~120 MB) y el navegador de render. Uso: python setup.py"""
import os, sys, subprocess, shutil, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "modelos"); os.makedirs(M, exist_ok=True)
BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
for src, dst in [("kokoro-v1.0.int8.onnx", "kokoro.onnx"), ("voices-v1.0.bin", "voces.bin")]:
    p = os.path.join(M, dst)
    if os.path.exists(p) and os.path.getsize(p) > 1_000_000: print("ya está:", dst); continue
    print("descargando", dst, "..."); urllib.request.urlretrieve(BASE + src, p)
subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "-r", os.path.join(HERE, "requirements.txt")])
subprocess.call([sys.executable, "-m", "playwright", "install", "chromium"])
print("ffmpeg:", shutil.which("ffmpeg") or "NO ENCONTRADO -> instálalo (Windows: winget install Gyan.FFmpeg | Mac: brew install ffmpeg)")
print("Listo.")
