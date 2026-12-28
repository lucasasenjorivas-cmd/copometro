#!/usr/bin/env python3
"""Estudio de Shorts: panel web local. Lanza `claude -p` con el comando /short y muestra el resultado.
Uso: python fabrica/estudio/servidor.py   ->  http://127.0.0.1:8765  (solo accesible desde tu PC)"""
import http.server, socketserver, json, os, sys, subprocess, threading, uuid, time, re, shutil, webbrowser, mimetypes
from urllib.parse import unquote, urlparse
HERE = os.path.dirname(os.path.abspath(__file__)); FAB = os.path.dirname(HERE); ROOT = os.path.dirname(FAB)
SAL = os.path.join(FAB, "salida"); DAT = os.path.join(HERE, "datos"); os.makedirs(SAL, exist_ok=True); os.makedirs(DAT, exist_ok=True)
PORT = int(os.environ.get("ESTUDIO_PUERTO", "8765")); JOBS = {}; LOCK = threading.Lock()
def claude_bin(): return os.environ.get("CLAUDE_BIN") or shutil.which("claude") or shutil.which("claude.cmd")
def leer_comando():
    t = open(os.path.join(ROOT, ".claude", "commands", "short.md"), encoding="utf-8").read()
    return re.sub(r"^---.*?---\s*", "", t, flags=re.S)
def construir_prompt(p):
    brief = f"{p['tema'].strip()}\n\nPreferencias del usuario:\n- Formato: {p.get('formato','auto')}\n- Voz: {p.get('voz','eleven:George')}\n- Tipo de gancho: {p.get('gancho','auto')}\n- Objetivo del canal: {p.get('objetivo','visualizaciones')}\n- Investigar en internet antes de escribir: {'sí (obligatorio, cita fuentes)' if p.get('investigar',True) else 'no'}\n- Notas: {p.get('notas','').strip() or 'ninguna'}"
    return leer_comando().replace("$ARGUMENTS", brief)
def lanzar(p):
    jid = uuid.uuid4().hex[:8]; job = {"id": jid, "estado": "en curso", "log": [], "inicio": time.time(), "videos": [], "tema": p["tema"]}; JOBS[jid] = job
    def run():
        antes = {f: os.path.getmtime(os.path.join(SAL, f)) for f in os.listdir(SAL)}
        cb = claude_bin()
        if not cb: job["log"].append("ERROR: no encuentro el comando `claude`. Instala Claude Code o define CLAUDE_BIN."); job["estado"] = "error"; return
        cmd = [cb, "-p", construir_prompt(p), "--allowedTools", "Bash,Read,Write,Edit,Glob,Grep,WebSearch,WebFetch"]
        try:
            pr = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
            for line in pr.stdout:
                with LOCK: job["log"].append(line.rstrip()); job["log"] = job["log"][-600:]
            pr.wait(); job["estado"] = "listo" if pr.returncode == 0 else f"error (código {pr.returncode})"
        except Exception as e: job["log"].append(f"ERROR: {e}"); job["estado"] = "error"
        job["videos"] = sorted(f for f in os.listdir(SAL) if f.endswith(".mp4") and os.path.getmtime(os.path.join(SAL, f)) > antes.get(f, 0))
        job["fin"] = time.time()
    threading.Thread(target=run, daemon=True).start(); return jid
def lista():
    out = []
    for f in sorted(os.listdir(SAL), key=lambda f: -os.path.getmtime(os.path.join(SAL, f))):
        if not f.endswith(".mp4"): continue
        meta = {}; mp = os.path.join(SAL, f[:-4]+".json")
        if os.path.exists(mp):
            try: meta = json.load(open(mp, encoding="utf-8"))
            except Exception: pass
        out.append({"archivo": f, "meta": meta, "mtime": os.path.getmtime(os.path.join(SAL, f))})
    return out
def res_path(): return os.path.join(DAT, "resultados.json")
def leer_res():
    try: return json.load(open(res_path(), encoding="utf-8"))
    except Exception: return []
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def _j(s, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode(); s.send_response(code); s.send_header("Content-Type", "application/json; charset=utf-8"); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s):
        u = urlparse(s.path); p = unquote(u.path)
        if p in ("/", "/index.html"):
            b = open(os.path.join(HERE, "index.html"), "rb").read(); s.send_response(200); s.send_header("Content-Type", "text/html; charset=utf-8"); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
        elif p == "/favicon.ico": s.send_response(204); s.end_headers()
        elif p == "/api/estado": s._j({"claude": bool(claude_bin()), "fal": bool(os.environ.get("FAL_KEY")), "carpeta": ROOT})
        elif p == "/api/lista": s._j(lista())
        elif p == "/api/resultados": s._j(leer_res())
        elif p.startswith("/api/trabajo/"):
            j = JOBS.get(p.rsplit("/", 1)[1]); s._j({**j, "log": j["log"][-80:]} if j else {"estado": "no existe"}, 200 if j else 404)
        elif p.startswith("/videos/"):
            f = os.path.basename(p); fp = os.path.join(SAL, f)
            if not os.path.isfile(fp): s.send_error(404); return
            size = os.path.getsize(fp); rng = s.headers.get("Range"); a, b = 0, size-1
            if rng and (m := re.match(r"bytes=(\d*)-(\d*)", rng)):
                a = int(m.group(1) or 0); b = int(m.group(2)) if m.group(2) else size-1; s.send_response(206); s.send_header("Content-Range", f"bytes {a}-{b}/{size}")
            else: s.send_response(200)
            s.send_header("Content-Type", mimetypes.guess_type(fp)[0] or "video/mp4"); s.send_header("Accept-Ranges", "bytes"); s.send_header("Content-Length", str(b-a+1)); s.end_headers()
            with open(fp, "rb") as fh:
                fh.seek(a); left = b-a+1
                while left > 0:
                    ch = fh.read(min(65536, left))
                    if not ch: break
                    try: s.wfile.write(ch)
                    except Exception: break
                    left -= len(ch)
        else: s.send_error(404)
    def do_POST(s):
        n = int(s.headers.get("Content-Length", 0)); d = json.loads(s.rfile.read(n) or b"{}")
        if s.path == "/api/crear":
            if not (d.get("tema") or "").strip(): s._j({"error": "Escribe un tema"}, 400); return
            s._j({"id": lanzar(d)})
        elif s.path == "/api/resultados":
            r = leer_res(); v = d.get("video")
            if not v: s._j({"error": "falta video"}, 400); return
            r = [x for x in r if x.get("video") != v]+[d]; json.dump(r, open(res_path(), "w", encoding="utf-8"), ensure_ascii=False, indent=1); s._j({"ok": True})
        else: s.send_error(404)
class T(socketserver.ThreadingMixIn, http.server.HTTPServer): daemon_threads = True
if __name__ == "__main__":
    srv = T(("127.0.0.1", PORT), H); url = f"http://127.0.0.1:{PORT}"; print("Estudio de Shorts en", url, "(Ctrl+C para parar)")
    if not os.environ.get("FAL_KEY"): print("AVISO: falta la variable FAL_KEY (voz e imágenes con fal.ai).")
    if not claude_bin(): print("AVISO: no encuentro el comando `claude`.")
    try: webbrowser.open(url)
    except Exception: pass
    srv.serve_forever()
