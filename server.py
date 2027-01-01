import sys
import ctypes
import glob
import json
import os
import socket
import subprocess
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from modules.telemetry import collect_telemetry
from modules.tasks import list_tasks, add_task, toggle_task, delete_task
from modules.agent import list_models, list_running_models, unload_model, chat_with_ollama

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).parent
    RESOURCE_DIR = Path(sys._MEIPASS)
else:
    BASE_DIR = Path(__file__).parent
    RESOURCE_DIR = BASE_DIR

WEB_DIR = RESOURCE_DIR / "web"
PORT = 8090



SERVICES = {
    "personal_assistant": "http://127.0.0.1:8080",
    "byte_pocket_server": "http://127.0.0.1:8000/health",
    "ollama": "http://127.0.0.1:11434",
}

# Códigos de teclas virtuais de mídia do Windows (user32.keybd_event)
MEDIA_KEYS = {
    "play_pause": 0xB3,
    "next": 0xB0,
    "prev": 0xB1,
    "vol_up": 0xAF,
    "vol_down": 0xAE,
    "mute": 0xAD,
}


def press_media_key(action: str) -> bool:
    vk = MEDIA_KEYS.get(action)
    if vk is None:
        return False
    KEYEVENTF_KEYUP = 0x0002
    ctypes.windll.user32.keybd_event(vk, 0, 0, 0)
    ctypes.windll.user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
    return True


def get_windows_clipboard() -> str:
    try:
        out = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"],
            stderr=subprocess.DEVNULL,
            timeout=3,
        )
        return out.decode("utf-8", errors="replace").rstrip("\r\n")
    except Exception:
        return ""


def set_windows_clipboard(text: str) -> bool:
    try:
        proc = subprocess.Popen(
            ["powershell", "-NoProfile", "-Command", "Set-Clipboard -Value ([Console]::In.ReadToEnd())"],
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        proc.communicate(input=text.encode("utf-8"), timeout=3)
        return proc.returncode == 0
    except Exception:
        return False


def start_ollama():
    if check_url("http://127.0.0.1:11434"):
        print("[MACRO] Ollama já está online na porta 11434.")
        return
    subprocess.Popen(
        ["cmd", "/c", "start", "Ollama Server", "ollama", "serve"],
        shell=True,
    )
    
def open_gemini_desktop():
    base_dir = r"C:\Users\romul\AppData\Local\Google\Gemini"
    
    
    candidates = [
        os.path.join(base_dir, "Gemini.exe"),
        *sorted(glob.glob(os.path.join(base_dir, "app-*", "Gemini.exe")), reverse=True),
    ]
    
    for exe in candidates:
        if os.path.exists(exe):
            subprocess.Popen([exe])
            return
        
    subprocess.Popen(["start", "https://gemini.google.com"], shell=True)


def lock_windows():
    ctypes.windll.user32.LockWorkStation()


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

        if self.path == "/api/clipboard":
            self._send_json({"ok": True, "text": get_windows_clipboard()})
            return

        if self.path == "/api/agent/models":
            models = list_models()
            self._send_json({
                "ok": True,
                "models": models,
                "online": len(models) > 0 or check_url("http://127.0.0.1:11434"),
            })
            return

        if self.path == "/api/agent/ps":
            self._send_json({"ok": True, "running": list_running_models()})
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

        if self.path.startswith("/api/media/"):
            action = self.path.split("/api/media/", 1)[1].strip("/")
            if press_media_key(action):
                self._send_json({"ok": True, "action": action})
            else:
                self._send_json({"ok": False, "error": f"Acao de midia '{action}' invalida"}, 400)
            return

        if self.path == "/api/clipboard":
            try:
                payload = self._read_json()
                text = str(payload.get("text", ""))
                ok = set_windows_clipboard(text)
                self._send_json({"ok": ok}, 200 if ok else 500)
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, 400)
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

        if self.path == "/api/agent/unload":
            try:
                payload = self._read_json()
                model = payload.get("model", "")
                if not model:
                    self._send_json({"ok": False, "error": "Modelo nao informado"}, 400)
                    return
                result = unload_model(model)
                self._send_json(result, 200 if result.get("ok") else 502)
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, 500)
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