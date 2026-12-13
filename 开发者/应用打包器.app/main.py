# -*- coding: utf-8 -*-
"""Soso OS 内嵌打包器：按 app.json 里的 pack_mode 打 .app / .aupd / .upd"""
import os
import tkinter as tk
import tkinter.filedialog as filedialog


def create_ui(parent, soso=None):
    meta = getattr(soso, "meta", {}) if soso is not None else {}
    mode = str(meta.get("pack_mode") or "app").strip()
    titles = {
        "app": "应用打包器（.app）",
        "aupd": "应用更新打包器（.aupd）",
        "upd": "系统更新打包器（.upd）",
    }
    title = titles.get(mode, "打包器")

    manager = None
    if soso is not None:
        manager = soso.os_app.get_package_manager()

    root_bg = parent.cget("bg")
    frame = tk.Frame(parent, bg=root_bg)
    frame.pack(fill="both", expand=True, padx=16, pady=16)

    tk.Label(frame, text=title, font=("Microsoft YaHei UI", 15, "bold"),
             bg=root_bg).pack(anchor="w")

    src_row = tk.Frame(frame, bg=root_bg)
    src_row.pack(fill="x", pady=(14, 6))
    tk.Label(src_row, text="源目录：", bg=root_bg, width=8, anchor="w").pack(side="left")
    src_var = tk.StringVar()
    tk.Entry(src_row, textvariable=src_var).pack(side="left", fill="x", expand=True)

    def browse():
        chosen = filedialog.askdirectory(parent=parent.winfo_toplevel(), title="选择要打包的目录")
        if chosen:
            src_var.set(chosen)

    tk.Button(src_row, text="浏览…", command=browse).pack(side="left", padx=(8, 0))

    version_var = tk.StringVar()
    note_var = tk.StringVar()
    developer_var = tk.StringVar()

    if mode in ("aupd", "upd"):
        v_row = tk.Frame(frame, bg=root_bg)
        v_row.pack(fill="x", pady=6)
        tk.Label(v_row, text="新版本：", bg=root_bg, width=8, anchor="w").pack(side="left")
        tk.Entry(v_row, textvariable=version_var).pack(side="left", fill="x", expand=True)

        n_row = tk.Frame(frame, bg=root_bg)
        n_row.pack(fill="x", pady=6)
        tk.Label(n_row, text="说明：", bg=root_bg, width=8, anchor="w").pack(side="left")
        tk.Entry(n_row, textvariable=note_var).pack(side="left", fill="x", expand=True)

        d_row = tk.Frame(frame, bg=root_bg)
        d_row.pack(fill="x", pady=6)
        tk.Label(d_row, text="发布者：", bg=root_bg, width=8, anchor="w").pack(side="left")
        tk.Entry(d_row, textvariable=developer_var).pack(side="left", fill="x", expand=True)

    out = tk.Text(frame, height=8, wrap="word", state="disabled")
    out.pack(fill="both", expand=True, pady=(12, 8))

    def log(message):
        out.configure(state="normal")
        out.insert("end", str(message) + "\n")
        out.see("end")
        out.configure(state="disabled")

    def do_pack():
        source = src_var.get().strip()
        if not source:
            log("请先选择源目录。")
            return
        if not os.path.isdir(source):
            log("目录不存在：%s" % source)
            return
        if manager is None:
            log("拿不到系统包管理器。")
            return
        try:
            if mode == "app":
                result = manager.pack_app(source, log=log)
                log("完成：%s" % result["path"])
                if soso is not None:
                    soso.notify("打包完成", result["path"])
            elif mode == "aupd":
                result = manager.pack_update(
                    source,
                    version=version_var.get().strip() or None,
                    note=note_var.get().strip(),
                    developer=developer_var.get().strip() or None,
                    log=log)
                log("完成：%s" % result.get("path", ""))
                if soso is not None:
                    soso.notify("应用更新包已生成", result.get("path", ""))
            else:
                result = manager.pack_system_update(
                    source,
                    version=version_var.get().strip() or None,
                    note=note_var.get().strip(),
                    developer=developer_var.get().strip() or None,
                    log=log)
                log("完成：%s" % result.get("path", ""))
                if soso is not None:
                    soso.notify("系统更新包已生成", result.get("path", ""))
        except Exception as error:
            log("打包失败：%s" % error)
            if soso is not None:
                soso.message("打包失败", str(error))

    tk.Button(frame, text="开始打包", command=do_pack, padx=16, pady=6).pack(anchor="w")
    return frame
