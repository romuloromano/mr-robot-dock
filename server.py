import ctypes
import json
import socket
import subprocess
import urllib.error
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from modules.telemetry import collect_telemetry
from modules.tasks import list_tasks, add_task, toggle_task, delete_task
from modules.agent import list_models, chat_with_ollama

BASE_DIR = Path(__file__).parent
WEB_DIR = BASE_DIR / "web"
PORT = 8090

BYTE_POCKET_VOICE_URL = "http://127.0.0.1:8000/pocket/voice"

SERVICES = {
    "personal_assistant": "http://127.0.0.1:8080",
    "byte_pocket_server": "http://127.0.0.1:8000/health",
    "ollama": "http://127.0.0.1:11434",
}


def start_ollama():
    if check_url("http://127.0.0.1:11434"):
        print("[MACRO] Ollama já está online na porta 11434.")
        return
    subprocess.Popen(
        ["cmd", "/c", "start", "Ollama Server", "ollama", "serve"],
        shell=True,
    )


def lock_windows():
    ctypes.windll.user32.LockWorkStation()


import glob
import os

def open_gemini_desktop():
    base_dir = r"C:\Users\romul\AppData\Local\Google\Gemini"
    
    # Procura o Gemini.exe na raiz ou na pasta app-* mais recente
    candidates = [
        os.path.join(base_dir, "Gemini.exe"),
        *sorted(glob.glob(os.path.join(base_dir, "app-*", "Gemini.exe")), reverse=True),
    ]
    
    for exe in candidates:
        if os.path.exists(exe):
            subprocess.Popen([exe])
            return

    # Fallback: se não encontrar o executável, abre no navegador
    subprocess.Popen(["start", "https://gemini.google.com"], shell=True)
    
    
MACROS = {
    # Linha 1
    "open_vscode": lambda: subprocess.Popen(["code"], shell=True),
    "open_terminal": lambda: subprocess.Popen(["wt"], shell=True),
    "open_assistant": lambda: subprocess.Popen(["start", "http://localhost:8080"], shell=True),
    "open_intellij": lambda: subprocess.Popen(["cmd", "/c", "start", "", "idea64"], shell=True),

    # Linha 2
    "open_chrome": lambda: subprocess.Popen(["cmd", "/c", "start", "", "chrome"], shell=True),
    "open_gemini": open_gemini_desktop,
    "open_ollama": start_ollama,
    "open_projects": lambda: subprocess.Popen(["explorer", r"D:\Projetos"]),

    # Linha 3
    "open_github": lambda: subprocess.Popen(["start", "https://github.com"], shell=True),
    "open_linkedin": lambda: subprocess.Popen(["start", "https://linkedin.com"], shell=True),
    "open_gmail": lambda: subprocess.Popen(["start", "https://mail.google.com"], shell=True),
    "lock_pc": lock_windows,
}


def get_local_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"


def check_url(url: str, timeout: float = 0.6) -> bool:
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=timeout):
            return True
    except Exception:
        return False


def build_agent_context() -> str:
    """Monta um contexto compacto com o estado atual do PC e tarefas pendentes."""
    t = collect_telemetry()
    tasks = list_tasks()
    pending = [x for x in tasks if not x.get("completed")]
    pending_str = ", ".join(x["title"] for x in pending[:5]) or "nenhuma tarefa pendente"
    return (
        "Você é o assistente local do mr-robot-dock rodando no PC do usuário. "
        "Responda em português brasileiro, de forma direta, técnica e curta (ideal para tela de celular).\n"
        f"Status do PC: CPU {t['cpu_percent']}%, RAM {t['ram']['percent']}% ({t['ram']['used_gb']}/{t['ram']['total_gb']} GB), uptime {t['uptime']}.\n"
        f"Tarefas pendentes hoje: {pending_str}."
    )


def proxy_voice_to_byte_pocket(wav_bytes: bytes, content_type: str = "audio/wav") -> tuple[bytes, str, int]:
    """Encaminha o áudio WAV do smartphone para o byte-pocket-server (:8000)."""
    req = urllib.request.Request(
        BYTE_POCKET_VOICE_URL,
        data=wav_bytes,
        headers={"Content-Type": content_type},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            ctype = resp.headers.get("Content-Type", "application/json; charset=utf-8")
            return resp.read(), ctype, resp.status
    except urllib.error.HTTPError as e:
        return e.read(), "application/json; charset=utf-8", e.code
    except Exception:
        err = json.dumps({
            "ok": False,
            "error": "byte-pocket-server offline na porta 8000.",
        }).encode("utf-8")
        return err, "application/json; charset=utf-8", 502


class DockHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def _send_json(self, data: dict, status: int = 200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw)

    def do_GET(self):
        if self.path == "/api/status":
            status = {name: check_url(url) for name, url in SERVICES.items()}
            self._send_json({"ok": True, "services": status})
            return

        if self.path == "/api/telemetry":
            try:
                self._send_json({"ok": True, "telemetry": collect_telemetry()})
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, 500)
            return

        if self.path == "/api/tasks":
            try:
                self._send_json({"ok": True, "tasks": list_tasks()})
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, 500)
            return

        if self.path == "/api/agent/models":
            models = list_models()
            self._send_json({
                "ok": True,
                "models": models,
                "online": len(models) > 0 or check_url("http://127.0.0.1:11434"),
            })
            return

        super().do_GET()

    def do_POST(self):
        if self.path.startswith("/api/macro/"):
            action = self.path.split("/api/macro/", 1)[1].strip("/")
            fn = MACROS.get(action)
            if not fn:
                self._send_json({"ok": False, "error": f"Macro '{action}' nao encontrada"}, 404)
                return
            try:
                fn()
                self._send_json({"ok": True, "executed": action})
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, 500)
            return

        if self.path == "/api/tasks":
            try:
                payload = self._read_json()
                task = add_task(
                    title=payload.get("title", ""),
                    category=payload.get("category", "Geral"),
                    time_str=payload.get("time", ""),
                )
                self._send_json({"ok": True, "task": task, "tasks": list_tasks()}, 201)
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, 400)
            return

        if self.path.startswith("/api/tasks/") and self.path.endswith("/toggle"):
            task_id = self.path.split("/api/tasks/", 1)[1].replace("/toggle", "").strip("/")
            if toggle_task(task_id):
                self._send_json({"ok": True, "tasks": list_tasks()})
            else:
                self._send_json({"ok": False, "error": "Tarefa nao encontrada"}, 404)
            return

        if self.path == "/api/agent/chat":
            try:
                payload = self._read_json()
                prompt = payload.get("prompt", "")
                model = payload.get("model") or "qwen2.5:3b"
                use_context = bool(payload.get("use_context", True))
                sys_prompt = build_agent_context() if use_context else ""
                result = chat_with_ollama(prompt=prompt, model=model, system_prompt=sys_prompt)
                self._send_json(result, 200 if result.get("ok") else 502)
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, 500)
            return

        if self.path == "/api/agent/voice":
            length = int(self.headers.get("Content-Length", 0))
            if length <= 0:
                self._send_json({"ok": False, "error": "Áudio vazio."}, 400)
                return
            wav_bytes = self.rfile.read(length)
            ctype = self.headers.get("Content-Type", "audio/wav")
            body, resp_ctype, status = proxy_voice_to_byte_pocket(wav_bytes, ctype)
            self.send_response(status)
            self.send_header("Content-Type", resp_ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        self._send_json({"ok": False, "error": "Rota nao encontrada"}, 404)

    def do_DELETE(self):
        if self.path.startswith("/api/tasks/"):
            task_id = self.path.split("/api/tasks/", 1)[1].strip("/")
            if delete_task(task_id):
                self._send_json({"ok": True, "tasks": list_tasks()})
            else:
                self._send_json({"ok": False, "error": "Tarefa nao encontrada"}, 404)
            return

        self._send_json({"ok": False, "error": "Rota nao encontrada"}, 404)

    def log_message(self, format, *args):
        print(f"[mr-robot-dock] {self.address_string()} - {format % args}")


if __name__ == "__main__":
    local_ip = get_local_ip()
    print("=" * 48)
    print("  mr-robot-dock // local-first command deck")
    print("=" * 48)
    print(f"  PC Local:    http://127.0.0.1:{PORT}")
    print(f"  Smartphone:  http://{local_ip}:{PORT}")
    print("  (Pressione Ctrl+C para encerrar)")
    print("=" * 48)

    server = ThreadingHTTPServer(("0.0.0.0", PORT), DockHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[mr-robot-dock] Encerrado.")