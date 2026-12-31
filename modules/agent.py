import json
import urllib.request
import urllib.error
from typing import Dict, Any, List

OLLAMA_BASE = "http://127.0.0.1:11434"


def list_models(timeout: float = 2.0) -> List[str]:
    """Lista os modelos instalados no Ollama local."""
    try:
        req = urllib.request.Request(f"{OLLAMA_BASE}/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return [m["name"] for m in data.get("models", []) if "name" in m]
    except Exception:
        return []


def chat_with_ollama(
    prompt: str,
    model: str = "qwen2.5:3b",
    system_prompt: str = "",
    timeout: float = 60.0,
) -> Dict[str, Any]:
    """Envia uma mensagem para o Ollama local e retorna a resposta."""
    clean_prompt = (prompt or "").strip()
    if not clean_prompt:
        return {"ok": False, "error": "Mensagem vazia."}

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": clean_prompt})

    payload = json.dumps({
        "model": model,
        "messages": messages,
        "stream": False,
    }).encode("utf-8")

    req = urllib.request.Request(
        f"{OLLAMA_BASE}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            reply = data.get("message", {}).get("content", "").strip()
            return {"ok": True, "reply": reply or "(sem resposta)", "model": model}
    except urllib.error.URLError:
        return {
            "ok": False,
            "error": "Ollama offline. Use o botão OLLAMA na aba MACRO para iniciar.",
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}