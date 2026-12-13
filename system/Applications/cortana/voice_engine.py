# -*- coding: utf-8 -*-
"""
Cortana 语音引擎
- speak(text): 用系统自带中文语音（Microsoft Huihui）让 Cortana 说话
- listen():   录制麦克风 -> 系统中文识别引擎 -> 返回文字
说明：本机若麦克风不可用，listen 会返回 (None, 错误信息)，程序自动回落到文字输入。
"""
import os
import shutil
import subprocess
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
HELPERS = os.path.join(HERE, "helpers")
TTS_PS1 = os.path.join(HELPERS, "tts.ps1")
STT_PS1 = os.path.join(HELPERS, "stt.ps1")

# 麦克风录音依赖（可选；没有麦克风时不影响程序运行）
try:
    import numpy as np
    import sounddevice as sd
    _HAS_MIC = True
except Exception:
    np = None
    sd = None
    _HAS_MIC = False


def _shell():
    """返回系统里可用的 PowerShell 可执行文件路径。"""
    for name in ("pwsh", "powershell", "powershell.exe"):
        p = shutil.which(name)
        if p:
            return p
    # 兜底：Windows 上 PowerShell 的固定位置
    fallback = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
    return fallback if os.path.exists(fallback) else "powershell"


def run_ps1(script, args, timeout=30):
    """对外公开的 PowerShell 脚本调用入口，返回 (ok, message)。"""
    return _run_ps1(script, args, timeout)


def _run_ps1(script, args, timeout=30):
    """运行一个 ps1 脚本，传参，超时返回 (ok, message)。"""
    cmd = [_shell(), "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", script]
    cmd += args
    try:
        p = subprocess.run(
            cmd,
            capture_output=True,
            timeout=timeout,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        return p.returncode == 0, p.stdout.decode("utf-8", "ignore").strip()
    except subprocess.TimeoutExpired:
        return False, "语音处理超时"


def speak(text, voice="Microsoft Huihui Desktop"):
    """让 Cortana 说话（异步，不阻塞界面）。"""
    if not text:
        return
    t = threading.Thread(target=_speak_sync, args=(text, voice), daemon=True)
    t.start()


def _speak_sync(text, voice):
    if not text:
        return
    fd, path = tempfile.mkstemp(suffix=".txt", prefix="cortana_tts_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        _run_ps1(TTS_PS1, ["-TextFile", path, "-Voice", voice], timeout=60)
    finally:
        try:
            os.remove(path)
        except OSError:
            pass


# ---------- 麦克风录音 ----------

def _candidate_devices():
    """返回候选的输入设备编号列表（默认输入优先，其余按顺序）。"""
    if not _HAS_MIC:
        return []
    try:
        default = sd.default.device[0] if sd.default.device[0] is not None else -1
    except Exception:
        default = -1
    cands = []
    if default >= 0:
        cands.append(default)
    try:
        for i, d in enumerate(sd.query_devices()):
            try:
                if d["max_input_channels"] > 0 and i not in cands:
                    cands.append(i)
            except Exception:
                continue
    except Exception:
        pass
    return cands


def _record_using_callback(device, path, max_sec):
    """用回调模式录音到 wav（兼容 WDM-KS / 阻塞不可用的设备）。"""
    if not _HAS_MIC:
        return False
    sr = 16000
    blocks = []

    def cb(indata, frames, t, status):
        blocks.append(indata.copy())

    stream = None
    try:
        stream = sd.InputStream(
            samplerate=sr, channels=1, dtype="int16", device=device,
            callback=cb, blocksize=int(sr * 0.1),
        )
        stream.start()
        import time
        time.sleep(max_sec)
        stream.stop()
    except Exception:
        try:
            if stream:
                stream.close()
        except Exception:
            pass
        return False
    try:
        stream.close()
    except Exception:
        pass
    if not blocks:
        return False
    data = np.concatenate(blocks)
    return _write_wav(path, sr, data)


def _record_using_blocking(device, path, max_sec):
    """用阻塞读取录音（简单可靠，多数设备可用）。"""
    if not _HAS_MIC:
        return False
    import time
    sr = 16000
    stream = None
    chunks = []
    try:
        stream = sd.InputStream(samplerate=sr, channels=1, dtype="int16", device=device)
        stream.start()
        total = 0
        while total < max_sec:
            data = stream.read(int(sr * 0.25))
            chunks.append(data)
            total += 0.25
        stream.stop()
        stream.close()
    except Exception:
        try:
            if stream:
                stream.close()
        except Exception:
            pass
        return False
    if not chunks:
        return False
    return _write_wav(path, sr, np.concatenate(chunks))


def _write_wav(path, sr, data_int16):
    import wave
    data_int16 = data_int16.flatten()
    try:
        with wave.open(path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes(data_int16.tobytes())
        return os.path.getsize(path) > 44
    except Exception:
        return False


def listen(max_sec=5):
    """录制麦克风并识别。返回 (文字或 None, 错误信息或 None)。"""
    if not _HAS_MIC:
        return None, "未安装录音模块，麦克风不可用"
    fd, wav = tempfile.mkstemp(suffix=".wav", prefix="cortana_mic_")
    os.close(fd)
    ok = False
    try:
        for dev in _candidate_devices():
            if _record_using_blocking(dev, wav, max_sec):
                ok = True
                break
            if _record_using_callback(dev, wav, max_sec):
                ok = True
                break
        if not ok:
            return None, "这台电脑没有检测到可用的麦克风"
        resfile = wav + ".txt"
        _run_ps1(STT_PS1, ["-WavFile", wav, "-ResultFile", resfile], timeout=60)
        if os.path.exists(resfile):
            with open(resfile, "r", encoding="utf-8") as f:
                text = f.read().strip()
            try:
                os.remove(resfile)
            except OSError:
                pass
            if not text:
                return None, "没有听清，请再说一遍"
            return text, None
        return None, "语音识别失败"
    finally:
        try:
            os.remove(wav)
        except OSError:
            pass


if __name__ == "__main__":
    # 自测
    if len(sys.argv) > 1 and sys.argv[1] == "speak":
        speak("你好，我是 Cortana")
        import time
        time.sleep(4)
        print("speak done")
    else:
        t, err = listen(4)
        print("text:", t, "err:", err)
