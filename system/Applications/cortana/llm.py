# -*- coding: utf-8 -*-
"""
Cortana 的大脑：接入本地 Ollama
- 自动启动 Ollama 服务（如果没在运行）
- 自动挑选一个可用的 qwen2.5 模型
- chat(user, history) -> 回复文字
"""
import json
import os
import shutil
import subprocess
import threading
import urllib.request

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_BASE = OLLAMA_HOST + "/api"
OLLAMA_EXE_CANDIDATES = [
    r"C:\Users\L\AppData\Local\Programs\Ollama\ollama.exe",
    r"C:\Program Files\Ollama\ollama.exe",
]

DEFAULT_MODEL = "qwen2.5:1.5b"   # 默认模型（快、够用；想更聪明可改 qwen2.5:7b）
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

_lock = threading.Lock()
_available = None


def _find_ollama_exe():
    for c in OLLAMA_EXE_CANDIDATES:
        if os.path.exists(c):
            return c
    return shutil.which("ollama")


def _reachable(timeout=2):
    try:
        urllib.request.urlopen(OLLAMA_BASE + "/tags", timeout=timeout)
        return True
    except Exception:
        return False


def ensure_server(timeout=20):
    """确保 Ollama 服务在运行。返回 True/False。"""
    global _available
    if _reachable():
        _available = True
        return True
    exe = _find_ollama_exe()
    if not exe:
        _available = False
        return False
    try:
        subprocess.Popen([exe, "serve"], creationflags=NO_WINDOW,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        _available = False
        return False
    # 轮询等待服务就绪
    for _ in range(int(timeout / 0.5)):
        import time
        time.sleep(0.5)
        if _reachable():
            _available = True
            return True
    _available = False
    return False


def available():
    """Ollama 是否可用（顺带保证服务在跑）。"""
    with _lock:
        return ensure_server()


def models():
    """返回可用模型名列表。"""
    if not ensure_server():
        return []
    try:
        with urllib.request.urlopen(OLLAMA_BASE + "/tags", timeout=5) as r:
            data = json.loads(r.read().decode())
        return [m["name"] for m in data.get("models", [])]
    except Exception:
        return []


def pick_model():
    """挑一个默认模型：优先 qwen2.5:1.5b，其次任一 qwen2.5，最后第一个。"""
    mods = models()
    if not mods:
        return DEFAULT_MODEL
    for pref in (DEFAULT_MODEL, "qwen2.5:7b", "qwen2.5:0.5b"):
        if pref in mods:
            return pref
    for m in mods:
        if "qwen" in m or "llama" in m:
            return m
    return mods[0]


def chat(user, history=None, model=None, max_tokens=200, timeout=180):
    """调用 Ollama 对话。返回回复文字；失败抛异常。"""
    if not ensure_server():
        raise RuntimeError("Ollama 服务不可用")
    if not model:
        model = pick_model()
    messages = [{"role": "system",
                 "content": "你是 Cortana，微软的语音助手。你的名字永远是 Cortana，不要自称其他名字。请用简体中文简短回答，语气活泼友好，不要啰嗦。"}]
    messages += (history or [])[-10:]
    messages.append({"role": "user", "content": user})
    body = json.dumps({
        "model": model,
        "messages": messages,
        "stream": False,
        "options": {"num_predict": max_tokens, "temperature": 0.7},
    }).encode("utf-8")
    req = urllib.request.Request(OLLAMA_BASE + "/chat", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["message"]["content"].strip()


if __name__ == "__main__":
    print("available:", available())
    print("models:", models())
    print("model:", pick_model())
    print("reply:", chat("用一句话回答：你是谁？"))
