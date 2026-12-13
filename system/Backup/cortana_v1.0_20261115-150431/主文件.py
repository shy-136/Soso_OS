# -*- coding: utf-8 -*-
"""
Cortana —— 桌面语音助手（Windows）
· 中央那个蓝色双环就是 Cortana 本人，会像真的她一样缓缓转动
· 支持文字输入 + 语音输出（系统中文语音）+ 语音输入（有麦克风时）
· 输入“帮助”查看她能做什么
运行：python Cortana.py
"""
import os
import re
import subprocess
import sys
import threading
import time
import webbrowser
from datetime import datetime

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

import voice_engine
import llm

HERE = os.path.dirname(os.path.abspath(__file__))
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

# Cortana 的图标：直接引用项目里的 PNG（显示时把白底转透明，让蓝色双环干净地浮在黑色窗口上）
ICON_FILE = os.path.join(HERE, "图标和样子.png")
VOLUME_PS1 = os.path.join(HERE, "helpers", "volume.ps1")

# ---------- 颜色 ----------
COL_BG       = "#0B0F14"   # 近黑背景
COL_RING_OUT = "#2FA8E8"   # 外环：Cortana 蓝
COL_RING_IN  = "#A5DBF8"   # 内环：浅蓝
COL_GREET    = "#6FC7F5"
COL_TEXT     = "#E6F1F8"
COL_USER     = "#9BD4F7"
COL_MUTE     = "#5A6B78"
COL_BTN      = "#0E9BE6"
COL_BTN_HV   = "#2FA8E8"


def now_hms():
    return datetime.now().strftime("%H:%M:%S")


def now_date():
    d = datetime.now()
    week = "一二三四五六日"[d.weekday()]
    return d.strftime("%Y年%m月%d日"), week


class CortanaApp:
    def __init__(self, root):
        self.root = root
        if hasattr(root, "title"):
            root.title("Cortana")
        root.configure(bg=COL_BG)
        if hasattr(root, "geometry"):
            root.geometry("520x720")
        if hasattr(root, "minsize"):
            root.minsize(420, 600)
        self._busy = False
        self._history = []      # 对话历史（给 Ollama）
        self._ollama_ok = False
        self._countdown_left = 0

        self._build_ring()
        self._build_log()
        self._build_input()
        self._build_status()

        # 后台探测 Ollama，决定能否真正对话
        self.root.after(200, self._init_llm)
        # 启动问候：她说的话，也说给你听
        self.root.after(600, self._greet)

    # ---------- 界面 ----------
    def _build_ring(self):
        self.canvas = tk.Canvas(self.root, width=300, height=280,
                                bg=COL_BG, highlightthickness=0)
        self.canvas.pack(pady=(24, 0))

        # 直接用项目里的 PNG 作为 Cortana 的样子
        self._icon_tk = None
        if os.path.exists(ICON_FILE):
            try:
                from PIL import Image, ImageTk
                img = Image.open(ICON_FILE).convert("RGBA")
                # 把白色背景转为透明，让蓝色双环干净地浮在黑色窗口上
                px = img.load()
                for y in range(img.height):
                    for x in range(img.width):
                        r, g, b, a = px[x, y]
                        if r > 238 and g > 238 and b > 238:
                            px[x, y] = (r, g, b, 0)
                target = 240
                if img.width > target:
                    img = img.resize((target, target), Image.LANCZOS)
                self._icon_tk = ImageTk.PhotoImage(img)
                self.canvas.create_image(150, 150, image=self._icon_tk)
            except Exception:
                self._icon_tk = None
        if self._icon_tk is None:
            # 兜底：文件读不到时画一个蓝色双环
            cx, cy, r_outer, r_inner = 150, 150, 118, 82
            for rr, w, col in ((r_outer, 15, COL_RING_OUT), (r_inner, 9, COL_RING_IN)):
                self.canvas.create_oval(cx - rr, cy - rr, cx + rr, cy + rr,
                                        outline=col, width=w)

        self.greet = tk.Label(self.root, text="Hi. I'm Cortana.",
                              bg=COL_BG, fg=COL_GREET,
                              font=("Segoe UI", 16, "bold"))
        self.greet.pack(pady=(0, 6))

    def _build_log(self):
        wrap = tk.Frame(self.root, bg=COL_BG)
        wrap.pack(fill="both", expand=True, padx=24, pady=(4, 8))
        self.log = scrolledtext.ScrolledText(
            wrap, bg="#0E141B", fg=COL_TEXT, insertbackground=COL_TEXT,
            relief="flat", borderwidth=0, wrap="word",
            font=("Microsoft YaHei UI", 11),
            highlightthickness=1, highlightbackground="#1B2A37",
        )
        self.log.pack(fill="both", expand=True)
        self.log.configure(state="disabled")

    def _build_input(self):
        bar = tk.Frame(self.root, bg=COL_BG)
        bar.pack(fill="x", padx=24, pady=(0, 10))
        self.entry = tk.Entry(bar, bg="#0E141B", fg=COL_TEXT,
                              insertbackground=COL_TEXT, relief="flat",
                              font=("Microsoft YaHei UI", 12),
                              highlightthickness=1, highlightbackground="#1B2A37")
        self.entry.pack(side="left", fill="x", expand=True, ipady=6)
        self.entry.bind("<Return>", lambda e: self.on_send())

        self.btn_mic = tk.Button(bar, text="🎤 语音", command=self.on_mic,
                                 bg=COL_BTN, fg="white", relief="flat",
                                 font=("Microsoft YaHei UI", 11, "bold"),
                                 activebackground=COL_BTN_HV, activeforeground="white",
                                 cursor="hand2", padx=12)
        self.btn_mic.pack(side="right", padx=(8, 0))

        self.btn_send = tk.Button(bar, text="发送", command=self.on_send,
                                  bg=COL_BTN, fg="white", relief="flat",
                                  font=("Microsoft YaHei UI", 11, "bold"),
                                  activebackground=COL_BTN_HV, activeforeground="white",
                                  cursor="hand2", padx=12)
        self.btn_send.pack(side="right", padx=(8, 0))

    def _build_status(self):
        self.status = tk.Label(self.root, text="", bg=COL_BG, fg=COL_MUTE,
                               anchor="w", font=("Microsoft YaHei UI", 9))
        self.status.pack(fill="x", padx=26, pady=(0, 12))

    # ---------- 日志 ----------
    def _log(self, who, text, color):
        self.log.configure(state="normal")
        self.log.insert("end", who + "  ", ("who",))
        self.log.insert("end", text + "\n\n", ("body",))
        self.log.tag_config("who", foreground=color, font=("Microsoft YaHei UI", 11, "bold"))
        self.log.tag_config("body", foreground=COL_TEXT, font=("Microsoft YaHei UI", 11))
        self.log.configure(state="disabled")
        self.log.see("end")

    def _add_user(self, text):
        self._log("你", text, COL_USER)

    def _add_cortana(self, text):
        self._log("Cortana", text, COL_GREET)

    # ---------- 处理 ----------
    def _greet(self):
        reply = "你好，我是 Cortana。你可以打字或点击“语音”和我说话，输入“帮助”看看我能做什么。"
        self._add_cortana(reply)
        voice_engine.speak(reply)

    def on_send(self):
        text = self.entry.get().strip()
        if not text:
            return
        self.entry.delete(0, "end")
        self._add_user(text)
        self._handle(text)

    def _set_status(self, msg):
        self.status.configure(text=msg)

    def on_mic(self):
        if self._busy:
            return
        self._busy = True
        self.btn_mic.configure(state="disabled")
        self._set_status("🎤 聆听中……请说话")
        self.root.update_idletasks()

        def work():
            text, err = voice_engine.listen(5)
            self.root.after(0, lambda: self._finish_mic(text, err))

        threading.Thread(target=work, daemon=True).start()

    def _finish_mic(self, text, err):
        self._busy = False
        self.btn_mic.configure(state="normal")
        if text:
            self._set_status("已听到：%s" % text)
            self._add_user(text)
            self._handle(text)
        else:
            self._set_status("麦克风不可用或未听清：%s" % (err or ""))
            self._add_cortana("抱歉，我没听清。你可以直接用下面的输入框打字告诉我。")

    def _handle(self, text):
        t = text.strip()
        low = t.lower()

        reply = self._local_command(t, low)
        if reply is not None:
            self._add_cortana(reply)
            voice_engine.speak(reply)
            return

        # 其余交给 Ollama 大脑
        self._ask_ollama(t)

    # ---------- 本机命令 ----------
    def _local_command(self, t, low):
        # 时间
        if any(k in t for k in ("几点了", "现在几点", "现在时间", "几点钟")) or low == "time":
            return "现在时间是 %s。" % now_hms()
        # 日期 / 星期
        if any(k in t for k in ("今天几号", "几月几号", "今天日期", "现在日期")) or low == "date":
            d, w = now_date()
            return "今天是 %s，星期%s。" % (d, w)
        if "星期" in t or "周几" in t:
            d, w = now_date()
            return "今天是星期%s。" % w
        # 电脑信息
        if any(k in t for k in ("电脑信息", "系统信息", "你的电脑", "主机名", "computer")):
            return "我在 %s 上运行，操作系统是 %s。" % (
                os.environ.get("COMPUTERNAME", "这台电脑"), sys.platform)
        # 音量
        r = self._try_volume(t)
        if r is not None:
            return r
        # 锁屏
        if re.search(r"锁屏|锁定\s*(屏幕|电脑|系统)", t):
            try:
                subprocess.Popen(["rundll32.exe", "user32.dll,LockWorkStation"],
                                 creationflags=NO_WINDOW)
                return "已帮你锁屏。"
            except Exception:
                return "锁屏失败。"
        # 关机 / 重启（带确认）
        if "关机" in t or "关闭电脑" in t:
            if messagebox.askyesno("关机确认", "确定要关机吗？"):
                try:
                    subprocess.Popen(["shutdown", "/s", "/t", "5"], creationflags=NO_WINDOW)
                    return "好的，5秒后关机。"
                except Exception:
                    return "关机失败。"
            return "好的，不关机了。"
        if "重启" in t or "重新启动" in t:
            if messagebox.askyesno("重启确认", "确定要重启吗？"):
                try:
                    subprocess.Popen(["shutdown", "/r", "/t", "5"], creationflags=NO_WINDOW)
                    return "好的，5秒后重启。"
                except Exception:
                    return "重启失败。"
            return "好的，不重启了。"
        # 读取 / 运行 / 打开 文件
        r = self._try_file(t)
        if r is not None:
            return r
        # 定时提醒 / 倒计时
        r = self._try_timer(t)
        if r is not None:
            return r
        # 打开程序
        if self._try_open(t):
            return "好的，已经帮你打开。"
        # 搜索
        if self._try_search(t):
            return "好的，我去网上帮你搜：%s。" % self._search_keyword(t)
        # 帮助
        if any(k in t for k in ("帮助", "能做什么", "会什么", "help", "commands")):
            return self._help_text()
        return None

    # ---------- 音量 ----------
    def _try_volume(self, t):
        vol = voice_engine.run_ps1
        if "静音" in t:
            vol(VOLUME_PS1, ["-Action", "mute"], timeout=15)
            return "已静音。"
        if re.search(r"解除静音|取消静音|恢复声音", t):
            vol(VOLUME_PS1, ["-Action", "unmute"], timeout=15)
            return "已恢复声音。"
        m = re.search(r"(?:音量|声音)[^%\d]{0,6}(\d{1,3})\s*%", t)
        if m:
            pct = int(m.group(1))
            ok, msg = vol(VOLUME_PS1, ["-Action", "set", "-Value", str(pct)], timeout=15)
            if msg == "OK":
                return "已将音量调到 %d%%。" % pct
            return "这台电脑不支持精确调音量，可以用“音量加大 / 减小 / 静音”。"
        if re.search(r"音量.*(加大|调大|升高|增大|调响)|(?:加大|调大)(音量|声音)", t):
            vol(VOLUME_PS1, ["-Action", "up", "-Steps", "10"], timeout=15)
            return "已加大音量。"
        if re.search(r"音量.*(减小|调小|降低|减弱|调轻)|(?:减小|调小)(音量|声音)", t):
            vol(VOLUME_PS1, ["-Action", "down", "-Steps", "10"], timeout=15)
            return "已减小音量。"
        if re.search(r"(?:音量|声音).*(多少|当前|几)", t):
            ok, msg = vol(VOLUME_PS1, ["-Action", "get"], timeout=15)
            if msg.startswith("OK|"):
                return "当前音量是 %s%%。" % msg.split("|")[1]
            if msg.startswith("MUTE|"):
                return "当前是静音状态（静音前音量 %s%%）。" % msg.split("|")[1]
            return "这台电脑读不到音量。"
        return None

    # ---------- 读取 / 运行 / 打开 文件 ----------
    def _clean_path(self, s):
        return s.strip().strip("\"'\u201c\u201d（()）").strip(" ，,。、")

    def _try_file(self, t):
        m = re.search(r"读取\s*(.+)", t)
        if m:
            p = self._clean_path(m.group(1))
            if not p or p in ("文件", "本地文件"):
                p = filedialog.askopenfilename(title="选择要读取的文件")
                if not p:
                    return "已取消。"
            return self._read_and_show(p)
        m = re.search(r"运行\s*(.+)", t)
        if m:
            p = self._clean_path(m.group(1))
            if not p:
                return "你想运行什么？直接说“运行 程序名或路径”。"
            return self._launch(p)
        m = re.search(r"打开\s*(.+)", t)
        if m:
            p = self._clean_path(m.group(1))
            if p and (os.path.exists(p) or re.match(r"^[A-Za-z]:[\\/]|^\\\\|^/", p)
                      or (os.path.splitext(p)[1] and not self._is_named_app(p))):
                return self._open_path(p)
        return None

    def _is_named_app(self, p):
        return any(k in p for k in ("记事本", "计算器", "画图", "浏览器", "资源管理器", "我的电脑", "设置"))

    def _read_and_show(self, p):
        if not os.path.exists(p):
            return "找不到这个文件：%s" % p
        content = None
        for enc in ("utf-8", "gbk"):
            try:
                with open(p, "r", encoding=enc, errors="replace") as f:
                    content = f.read(4000)
                break
            except Exception:
                continue
        if content is None:
            return "这个文件没法当文本读取（可能是二进制）。"
        tail = ""
        try:
            if os.path.getsize(p) > 4000:
                tail = "\n……（文件较长，只显示开头部分）"
        except Exception:
            pass
        return "文件 %s 的内容：\n%s%s" % (os.path.basename(p), content, tail)

    def _launch(self, p):
        try:
            subprocess.Popen([p], creationflags=NO_WINDOW)
            return "已运行：%s" % p
        except Exception:
            if os.path.exists(p):
                try:
                    os.startfile(p)
                    return "已打开：%s" % p
                except Exception:
                    return "打开失败：%s" % p
            return "没找到程序：%s" % p

    def _open_path(self, p):
        try:
            os.startfile(p)
            return "已打开：%s" % p
        except Exception:
            return "打开失败：%s" % p

    # ---------- 定时提醒 / 倒计时 ----------
    def _to_seconds(self, n, unit):
        if unit == "小时":
            return n * 3600
        if unit in ("分钟", "分"):
            return n * 60
        return n

    def _try_timer(self, t):
        m = re.search(r"(?:倒计时|计时)\s*(\d+)\s*(小时|分钟|分|秒)", t)
        if m:
            secs = self._to_seconds(int(m.group(1)), m.group(2))
            self._start_countdown(secs)
            return "好的，倒计时 %d 秒开始。" % secs
        m = re.search(r"提醒(?:我)?\s*(\d+)\s*(小时|分钟|分|秒)\s*(?:后)?\s*(.*)$", t)
        if not m:
            m = re.search(r"(\d+)\s*(小时|分钟|分|秒)\s*(?:后)?\s*提醒(?:我)?\s*(.*)$", t)
        if m:
            secs = self._to_seconds(int(m.group(1)), m.group(2))
            task = m.group(3).strip() or "时间到了"
            self._schedule_reminder(secs, task)
            unit = "小时" if m.group(2) == "小时" else ("分钟" if m.group(2) in ("分钟", "分") else "秒")
            return "好的，%d%s后提醒你：%s。" % (int(m.group(1)), unit, task)
        return None

    def _schedule_reminder(self, secs, task):
        def fire():
            self.root.after(0, lambda: self._ring_reminder(task))
        threading.Timer(secs, fire).start()

    def _ring_reminder(self, task):
        msg = "⏰ 提醒：%s" % task
        self._set_status(msg)
        self._add_cortana(msg)
        voice_engine.speak("提醒，" + task)

    def _start_countdown(self, secs):
        self._countdown_left = secs
        self._set_status("⏳ 倒计时 %d 秒" % secs)
        self.root.after(1000, self._countdown_tick)

    def _countdown_tick(self):
        self._countdown_left -= 1
        if self._countdown_left <= 0:
            self._set_status("")
            self._add_cortana("⏰ 倒计时结束！")
            voice_engine.speak("时间到，倒计时结束")
            return
        if self._countdown_left <= 10 or self._countdown_left % 30 == 0:
            self._set_status("⏳ 还剩 %d 秒" % self._countdown_left)
        self.root.after(1000, self._countdown_tick)

    # ---------- Ollama 大脑 ----------
    def _init_llm(self):
        def work():
            ok = llm.available()
            self.root.after(0, lambda: self._llm_ready(ok))
        threading.Thread(target=work, daemon=True).start()

    def _llm_ready(self, ok):
        self._ollama_ok = ok
        if ok:
            self._set_status("已接入 Ollama 大脑（%s）" % llm.pick_model())
        else:
            self._set_status("未检测到 Ollama，只能执行固定命令")

    def _ask_ollama(self, text):
        self._busy = True
        self._set_status("🤔 思考中……")
        self.root.update_idletasks()

        def work():
            try:
                reply = llm.chat(text, self._history)
                self._history.append({"role": "user", "content": text})
                self._history.append({"role": "assistant", "content": reply})
                self.root.after(0, lambda: self._finish_ollama(reply, None))
            except Exception as e:
                self.root.after(0, lambda: self._finish_ollama(None, str(e)))

        threading.Thread(target=work, daemon=True).start()

    def _finish_ollama(self, reply, err):
        self._busy = False
        if reply:
            self._set_status("")
            self._add_cortana(reply)
            voice_engine.speak(reply)
        else:
            self._set_status("Ollama 不可用或出错了：%s" % (err or ""))
            self._add_cortana("抱歉，我的大脑（Ollama）现在没连上，只能先帮你做固定的命令。输入“帮助”看看。")

    def _try_open(self, t):
        opens = {
            "记事本": ["notepad.exe"],
            "计算器": ["calc.exe"],
            "画图": ["mspaint.exe"],
            "资源管理器": ["explorer.exe"],
            "我的电脑": ["explorer.exe"],
            "设置": None,  # 特殊处理
        }
        for key, args in opens.items():
            if key in t:
                try:
                    if args is None:
                        os.startfile("ms-settings:")
                    else:
                        subprocess.Popen(args, creationflags=NO_WINDOW)
                    return True
                except Exception:
                    return False
        if "浏览器" in t:
            try:
                webbrowser.open("https://www.bing.com")
                return True
            except Exception:
                return False
        return False

    def _search_keyword(self, t):
        kw = t.replace("搜索", "").replace("帮我搜", "").replace("查一下", "").replace("搜一下", "")
        return kw.strip(" ：:，,。")

    def _try_search(self, t):
        for k in ("搜索", "帮我搜", "查一下", "搜一下"):
            if k in t:
                kw = self._search_keyword(t)
                if kw:
                    try:
                        webbrowser.open("https://www.bing.com/search?q=" + kw)
                        return True
                    except Exception:
                        return False
        return False

    def _help_text(self):
        return ("我可以做这些事：\n"
                "· 随便聊天（已接入 Ollama 大脑）\n"
                "· 时间 / 日期 / 星期几\n"
                "· 音量：音量调到50% / 音量加大 / 静音\n"
                "· 锁屏 / 关机 / 重启\n"
                "· 读取 [文件路径]  /  运行 [程序]  /  打开 [路径]\n"
                "· 倒计时 5分钟  /  10分钟后提醒我喝水\n"
                "· 搜索 天气   （帮我上网查）\n"
                "· 电脑信息\n"
                "· 点击“语音”按钮可以直接说话")


def create_ui(parent, soso=None):
    """内嵌入口：在 Soso OS 的应用窗口里画 Cortana"""
    parent.configure(bg=COL_BG)
    return CortanaApp(parent)


def main():
    root = tk.Tk()
    CortanaApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
