import json
import urllib.error
import urllib.request


OLLAMA_BASE_URL = "http://127.0.0.1:11434"


def list_models() -> list[str]:
    """Lista os modelos instalados no Ollama local (/api/tags)."""
    try:
        req = urllib.request.Request(f"{OLLAMA_BASE_URL}/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=2.0) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return [m["name"] for m in data.get("models", []) if "name" in m]
    except Exception:
        return []


def list_running_models() -> list[dict]:
    """Retorna os modelos atualmente carregados na memória (/api/ps)."""
    try:
        req = urllib.request.Request(f"{OLLAMA_BASE_URL}/api/ps", method="GET")
        with urllib.request.urlopen(req, timeout=2.0) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            result = []
            for m in data.get("models", []):
                size_bytes = m.get("size", 0) or 0
                vram_bytes = m.get("size_vram", 0) or 0
                result.append({
                    "name": m.get("name", "unknown"),
                    "size_gb": round(size_bytes / (1024 ** 3), 2),
                    "vram_gb": round(vram_bytes / (1024 ** 3), 2),
                    "processor": "GPU" if vram_bytes > 0 else "CPU",
                })
            return result
    except Exception:
        return []


def unload_model(model: str) -> dict:
    """Descarrega o modelo da RAM/VRAM imediatamente (keep_alive: 0)."""
    payload = {
        "model": model,
        "prompt": "",
        "keep_alive": 0,
    }
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{OLLAMA_BASE_URL}/api/generate",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5.0) as resp:
            if resp.status == 200:
                return {"ok": True, "unloaded": model}
            return {"ok": False, "error": f"HTTP {resp.status}"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def chat_with_ollama(prompt: str, model: str = "qwen2.5:3b", system_prompt: str = "") -> dict:
    """Envia uma pergunta para o Ollama local (/api/chat)."""
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
    }
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{OLLAMA_BASE_URL}/api/chat",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    
    try:
        with urllib.request.urlopen(req, timeout=90.0) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            reply = data.get("message", {}).get("content", "").strip()
            return {"ok": True, "reply": reply or "(resposta vazia)"}
    except urllib.error.HTTPError as e:
        return {"ok": False, "error": f"Ollama HTTP {e.code}"}
    except Exception as e:
        return {"ok": False, "error": f"Ollama offline ou timeout: {e}"}