#!/usr/bin/env python3
"""Private Ollama bridge for JARVIS AI Studio. Standard library only."""
import hmac
import json
import os
import secrets
import sys
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8765
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
ALLOWED_ORIGIN = "https://adamkhattouti999-prog.github.io"
TOKEN_FILE = Path(__file__).with_name(".jarvis_token")
MAX_BYTES = 100_000

def get_token():
    custom = os.environ.get("JARVIS_TOKEN", "").strip()
    if custom:
        return custom
    if TOKEN_FILE.exists():
        return TOKEN_FILE.read_text(encoding="utf-8").strip()
    token = secrets.token_urlsafe(32)
    try:
        TOKEN_FILE.write_text(token + "\n", encoding="utf-8")
    except OSError as exc:
        sys.exit(f"No se pudo guardar el token: {exc}")
    return token

TOKEN = get_token()

class Handler(BaseHTTPRequestHandler):
    def _cors(self):
        origin = self.headers.get("Origin", "")
        if origin == ALLOWED_ORIGIN:
            self.send_header("Access-Control-Allow-Origin", ALLOWED_ORIGIN)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
            self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS, GET")

    def respond(self, status, data):
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self._cors()
        self.end_headers()
        self.wfile.write(payload)

    def authorized(self):
        header = self.headers.get("Authorization", "")
        supplied = header[7:] if header.startswith("Bearer ") else ""
        return bool(supplied) and hmac.compare_digest(supplied, TOKEN)

    def do_OPTIONS(self):
        if self.headers.get("Origin", "") != ALLOWED_ORIGIN:
            self.respond(403, {"error": "Origen no autorizado"})
            return
        self.send_response(204)
        self._cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        if self.path != "/health":
            self.respond(404, {"error": "No encontrado"})
        elif not self.authorized():
            self.respond(401, {"error": "Clave incorrecta"})
        else:
            self.respond(200, {"ok": True, "service": "jarvis-ollama-bridge"})

    def do_POST(self):
        if self.path != "/v1/chat/completions":
            self.respond(404, {"error": "Ruta incorrecta"})
            return
        origin = self.headers.get("Origin", "")
        if origin and origin != ALLOWED_ORIGIN:
            self.respond(403, {"error": "Origen no autorizado"})
            return
        if not self.authorized():
            self.respond(401, {"error": "Clave incorrecta"})
            return
        try:
            length = int(self.headers.get("Content-Length", "-1"))
            if not (0 < length <= MAX_BYTES):
                self.respond(413, {"error": "Petición demasiado grande o vacía"})
                return
            request = json.loads(self.rfile.read(length))
            model = request.get("model", "qwen2.5-coder:1.5b")
            messages = request.get("messages", [])
            if not isinstance(model, str) or not (1 <= len(model) <= 100):
                raise ValueError("Modelo no válido")
            if not isinstance(messages, list) or not (1 <= len(messages) <= 30):
                raise ValueError("Conversación no válida")
            clean = []
            for item in messages:
                if not isinstance(item, dict) or item.get("role") not in ("system", "user", "assistant") or not isinstance(item.get("content"), str):
                    raise ValueError("Mensaje no válido")
                clean.append({"role": item["role"], "content": item["content"][:24000]})
            body = json.dumps({"model": model, "messages": clean, "stream": False}).encode()
            outgoing = urllib.request.Request(OLLAMA_URL, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(outgoing, timeout=180) as result:
                data = json.loads(result.read(2_000_000))
            content = data.get("message", {}).get("content", "")
            self.respond(200, {"id": "jarvis-local", "object": "chat.completion", "choices": [{"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}]})
        except (ValueError, json.JSONDecodeError) as exc:
            self.respond(400, {"error": str(exc)})
        except urllib.error.HTTPError as exc:
            reason = exc.read(2000).decode("utf-8", "replace")
            self.respond(502, {"error": "Ollama no pudo generar la respuesta", "detail": reason})
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            self.respond(503, {"error": "Ollama no disponible: comprueba que esté iniciado y que tengas el modelo instalado.", "detail": str(exc)})

if __name__ == "__main__":
    print("\nJARVIS – Puente privado con Ollama")
    print("Escuchando SOLO en http://127.0.0.1:8765")
    print("Clave de acceso (cópiala en Conexión, NO en GitHub):")
    print(TOKEN)
    print("\nNo compartas esta clave. Mantén esta ventana abierta.\n")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
