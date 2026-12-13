# -*- coding: utf-8 -*-
"""
Soso OS 应用包支持模块：.app 应用包 + .aupd 应用更新包 + .upd 系统更新包

=============================== .app 应用包 ===============================
两种形态：
1) 文件夹形态：目录名以 .app 结尾，目录里必须有 app.json + 入口脚本（默认 main.py）
2) 单文件形态：一个 .app 文件，内容是 JSON 清单，必须带 code 字段（脚本会被写成 main.py）

app.json（应用清单）
{
  "id": "clock",             必需。只能包含字母、数字、下划线、短横线
  "name": "我的时钟",         必需。显示名称
  "version": "1.0",          版本号，支持 1.0 / 1.0.1 这种数字分段
  "icon": "🕒",               图标（emoji）
  "description": "说明",     简介
  "author": "作者",           作者
  "entry": "main.py",        入口脚本（相对应用目录），支持 .py/.pyw/.bat/.cmd/.exe
  "code": "import tkinter",  仅单文件 .app 使用：内联脚本
  "embed": true,              固定 true（写了 false 也会改回 true）：所有 app 都内嵌到 Soso OS 窗口里
  "embed_func": "create_ui",  内嵌入口函数名，入口脚本里必须有 def create_ui(parent, soso)
}

============================= .aupd 应用更新包 =============================
ZIP 压缩包，根目录（或 payload/ 子目录）里有 update.json，其余是覆盖用的新文件。

update.json
{
  "id": "clock",             必需。要更新的应用 id
  "version": "1.1",          必需。新版本号，必须比已安装版本高
  "name": "我的时钟",         可选。显示名称
  "note": "修复秒针",         可选。更新说明
  "files": ["main.py"],      可选。不写就自动收集包里除 update.json 外的全部文件
}

更新流程：先校验版本 → 备份旧版本到 system/Backup/ → 逐文件覆盖 → 回写清单版本号 → 更新 apps.json

============================= .upd 系统更新包 =============================
ZIP 压缩包，根目录（或 payload/ 子目录）里有 update.json，包里的文件按 system 目录的相对路径摆放。
只能覆盖 system 目录里的程序文件；Applications / Backup / users.json / apps.json 不动。

update.json
{
  "system_version": "3.1.1",  必需。新系统版本号，必须比当前系统版本高
  "name": "Soso OS 3.1.1",    可选。显示名称
  "note": "修复启动问题",      可选。更新说明
  "files": ["soso OS.py"],    可选。不写就自动收集包里除 update.json 外的全部文件
}

更新流程：先校验版本 → 把要覆盖的旧文件备份到 system/Backup/system_v<旧版本>_<时间>/ → 覆盖 → 记下新版本

=============================== 命令行 ===============================
  python soso_pkg.py list
  python soso_pkg.py install "我的时钟.app" [--force]
  python soso_pkg.py update "我的时钟-1.1.aupd"
  python soso_pkg.py update-system "SosoOS-3.1.1.upd"
  python soso_pkg.py open clock
  python soso_pkg.py uninstall clock
  python soso_pkg.py pack-app 「应用源目录」 [输出.app] [--id 新id]
                          打成 .app（强制内嵌），不写输出就放到 项目根/开发者/
  python soso_pkg.py pack 「应用目录」 [输出.aupd] [--version 1.1] [--note 修复秒针]
                          打成 .aupd，不写输出就放到 项目根/开发者/
  python soso_pkg.py pack-system 「一个像 system 的目录」 [输出.upd] [--version 3.1.1]
                          打成 .upd，不写输出就放到 项目根/系统开发者/
  （任意命令都可以加 --system-dir <目录> 用来指定另一个 Soso OS 的 system 目录）
"""

import ast
import hashlib
import hmac
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

APP_EXT = ".app"
AUPD_EXT = ".aupd"          # 应用更新包
UPD_EXT = ".upd"            # 系统更新包
MANIFEST_NAME = "app.json"
UPDATE_NAME = "update.json"
APPS_SUBDIR = "Applications"
BACKUP_SUBDIR = "Backup"
SYSTEM_VERSION_FILE = "system_version.json"
SYSTEM_VERSION_DEFAULT = "3.1"
DEVELOPER_FILE = "developer.json"
DEVELOPER_SUBDIR = "开发者"          # .app / .aupd 打包默认放这里
SYSTEM_DEVELOPER_SUBDIR = "系统开发者"   # .upd 打包默认放这里

ID_PATTERN = re.compile(r"^[A-Za-z0-9_\-]+$")


class PackageError(Exception):
    """应用包 / 更新包处理失败（提示文字可以直接展示给用户）"""


# ------------------------------------------------------------------ 工具函数
def version_key(version):
    """把版本号拆成可比较的键，1.0.1 > 1.0"""
    parts = []
    for segment in re.split(r"[.\-_+ ]+", str(version).strip().lower()):
        if not segment:
            continue
        match = re.match(r"^(\d+)(.*)$", segment)
        if match:
            parts.append((int(match.group(1)), match.group(2)))
        else:
            parts.append((0, segment))
    return parts


def compare_versions(v1, v2):
    """v1 > v2 返回 1，相等返回 0，小于返回 -1"""
    left, right = version_key(v1), version_key(v2)
    length = max(len(left), len(right))
    left += [(0, "")] * (length - len(left))
    right += [(0, "")] * (length - len(right))
    for a, b in zip(left, right):
        if a == b:
            continue
        return 1 if a > b else -1
    return 0


def bump_version(version):
    """1.2 -> 1.3"""
    match = re.match(r"^(\d+(?:\.\d+)*)", str(version).strip())
    if not match:
        return "1.0"
    numbers = match.group(1).split(".")
    numbers[-1] = str(int(numbers[-1]) + 1)
    return ".".join(numbers)


def dir_size(path):
    total = 0
    for root, _dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass
    return total


def human_size(num):
    num = float(num)
    for unit in ("B", "KB", "MB", "GB"):
        if num < 1024 or unit == "GB":
            if unit == "B":
                return "%d B" % num
            return "%.1f %s" % (num, unit)
        num /= 1024.0
    return "%.1f TB" % num


def _safe_name(text, fallback="backup"):
    text = re.sub(r"[^A-Za-z0-9_.\-]+", "_", str(text)).strip("._")
    return text or fallback


# ------------------------------------------------------------------ 管理器
def _sign_package(kind, ident, version, packed_by, secret):
    """更新包签名：用本机密钥给 类型+对象+版本+打包人 算一个 HMAC"""
    payload = "%s|%s|%s|%s" % (kind, ident, version, packed_by)
    return hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()


class PackageManager:
    """管理 Soso OS 的 .app 应用包和 .upd 更新包"""

    def __init__(self, system_dir=None, apps_file=None, python_exe=None):
        if system_dir is None:
            system_dir = os.path.dirname(os.path.abspath(__file__))
        self.system_dir = os.path.abspath(system_dir)
        self.apps_dir = os.path.join(self.system_dir, APPS_SUBDIR)
        self.backup_dir = os.path.join(self.system_dir, BACKUP_SUBDIR)
        if apps_file is None:
            apps_file = os.path.join(self.system_dir, "apps.json")
        self.apps_file = os.path.abspath(apps_file)
        self.python_exe = python_exe or sys.executable or "python"
        self.last_backup = None

    # -------------------------------------------------------------- 注册表
    def load_apps(self):
        if not os.path.exists(self.apps_file):
            return []
        try:
            with open(self.apps_file, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            return []
        return data if isinstance(data, list) else []

    def save_apps(self, apps):
        tmp_file = self.apps_file + ".tmp"
        with open(tmp_file, "w", encoding="utf-8") as f:
            json.dump(apps, f, ensure_ascii=False, indent=2)
        os.replace(tmp_file, self.apps_file)

    def find_record(self, app_id):
        for app in self.load_apps():
            if app.get("id") == app_id:
                return app
        return None

    def installed_apps(self):
        """已安装的 .app 应用包（顺带把目录里存在但注册表没记录的应用补回来）"""
        apps = self.load_apps()
        records = []
        for app in apps:
            if app.get("status") == "installed" and (app.get("type") == "app" or app.get("entry")):
                records.append(app)
        known = set(app.get("id") for app in records)
        if os.path.isdir(self.apps_dir):
            for name in sorted(os.listdir(self.apps_dir)):
                app_dir = os.path.join(self.apps_dir, name)
                manifest_file = os.path.join(app_dir, MANIFEST_NAME)
                if not os.path.isdir(app_dir) or not os.path.isfile(manifest_file):
                    continue
                if name in known:
                    continue
                try:
                    with open(manifest_file, "r", encoding="utf-8") as f:
                        manifest = json.load(f)
                except (OSError, ValueError):
                    continue
                record = {
                    "id": name,
                    "name": str(manifest.get("name") or name),
                    "description": str(manifest.get("description") or ""),
                    "version": str(manifest.get("version") or "1.0"),
                    "size": human_size(dir_size(app_dir)),
                    "icon": str(manifest.get("icon") or "🧩"),
                    "status": "installed",
                    "path": app_dir,
                    "type": "app",
                    "entry": str(manifest.get("entry") or "main.py"),
                    "author": str(manifest.get("author") or ""),
                }
                records.append(record)
        return records

    def app_directory(self, record):
        path = record.get("path") if record else None
        if path and os.path.isdir(path):
            return path
        return os.path.join(self.apps_dir, str(record.get("id") if record else ""))

    # -------------------------------------------------------------- JSON
    def _read_json(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except UnicodeDecodeError:
            try:
                with open(path, "r", encoding="utf-8-sig") as f:
                    return json.load(f)
            except Exception as error:
                raise PackageError("读取失败 (%s)：%s" % (os.path.basename(path), error))
        except ValueError as error:
            raise PackageError("JSON 解析失败 (%s)：%s" % (os.path.basename(path), error))
        except OSError as error:
            raise PackageError("读取失败 (%s)：%s" % (os.path.basename(path), error))

    def _write_json(self, path, data):
        directory = os.path.dirname(os.path.abspath(path))
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _require_embed_function(self, source, function_name, entry):
        """入口脚本里必须有 create_ui(parent, soso)，不然打进 Soso OS 里按不了"""
        try:
            tree = ast.parse(source)
        except SyntaxError as error:
            raise PackageError("入口脚本有语法错误（%s）：%s" % (entry, error))
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == function_name:
                return
        raise PackageError("所有 app 都要内嵌到 Soso OS 窗口里（不然按不了），"
                           "但 %s 里没有 %s(parent, soso) 函数" % (entry, function_name))

    # -------------------------------------------------------------- 清单
    def is_manifest_path(self, path):
        if os.path.isdir(path):
            return os.path.isfile(os.path.join(path, MANIFEST_NAME))
        return os.path.isfile(path) and str(path).lower().endswith(APP_EXT)

    def read_manifest(self, app_path):
        """读取并校验 .app 应用包清单"""
        app_path = os.path.abspath(app_path)
        if not os.path.exists(app_path):
            raise PackageError("找不到应用包：%s" % app_path)
        if os.path.isdir(app_path):
            manifest_file = os.path.join(app_path, MANIFEST_NAME)
            if not os.path.isfile(manifest_file):
                raise PackageError("不是有效的 .app：目录里缺少 %s" % MANIFEST_NAME)
            manifest = self._read_json(manifest_file)
        else:
            manifest = self._read_json(app_path)
        if not isinstance(manifest, dict):
            raise PackageError("%s 格式不正确，应该是 JSON 对象" % MANIFEST_NAME)
        manifest = self._normalize_manifest(manifest)

        has_code = bool(manifest.get("code"))
        function_name = manifest["embed_func"]
        if os.path.isdir(app_path):
            entry_path = os.path.join(app_path, *manifest["entry"].split("/"))
            if not os.path.isfile(entry_path) and not has_code:
                raise PackageError("应用包里缺少入口文件：%s" % manifest["entry"])
            if os.path.isfile(entry_path):
                if os.path.splitext(entry_path)[1].lower() not in (".py", ".pyw"):
                    raise PackageError("所有 app 都要内嵌到 Soso OS 窗口里（不然按不了），"
                                       "入口必须是 .py/.pyw：%s" % manifest["entry"])
                try:
                    with open(entry_path, "r", encoding="utf-8", errors="replace") as file:
                        source = file.read()
                except OSError as error:
                    raise PackageError("入口文件读不了：%s" % error)
                self._require_embed_function(source, function_name, manifest["entry"])
        else:
            if not has_code:
                raise PackageError("单文件 .app 需要在 JSON 里提供 code 字段（内联脚本）")
            self._require_embed_function(str(manifest.get("code") or ""), function_name, manifest["entry"])
        return manifest

    def _normalize_manifest(self, manifest):
        data = dict(manifest)
        app_id = str(data.get("id") or "").strip()
        if not app_id:
            raise PackageError("app.json 缺少 id 字段（只能包含字母、数字、下划线、短横线）")
        if not ID_PATTERN.match(app_id):
            raise PackageError("应用 id 不合法：%s（只能包含字母、数字、下划线、短横线）" % app_id)
        data["id"] = app_id
        data["name"] = str(data.get("name") or app_id).strip() or app_id
        data["version"] = str(data.get("version") or "1.0").strip() or "1.0"
        data["icon"] = str(data.get("icon") or "🧩")
        data["description"] = str(data.get("description") or "")
        data["author"] = str(data.get("author") or "")
        entry = str(data.get("entry") or "main.py").replace("\\", "/").strip()
        while entry.startswith("./"):
            entry = entry[2:]
        if not entry or entry.startswith("/") or ":" in entry or ".." in entry.split("/"):
            raise PackageError("entry 必须是应用目录内的相对路径：%s" % entry)
        data["entry"] = entry

        # 内嵌模式：embed 为 true 时由 Soso OS 直接在自己的窗口里调用 embed_func，不开独立进程
        # 所有 app 一律内嵌到 Soso OS 自己的窗口里，入口必须提供 create_ui(parent, soso)
        data["embed"] = True
        function_name = str(data.get("embed_func") or "create_ui").strip() or "create_ui"
        if not function_name.isidentifier():
            raise PackageError("embed_func 必须是合法的函数名：%s" % function_name)
        data["embed_func"] = function_name
        for key, fallback in (("embed_width", 820), ("embed_height", 620)):
            raw = data.get(key)
            try:
                value = fallback if raw in (None, "") else int(raw)
            except (TypeError, ValueError):
                raise PackageError("%s 必须是数字：%s" % (key, raw))
            data[key] = max(360, min(1600, value))
        return data

    # -------------------------------------------------------------- 安装
    def install_app(self, app_path, overwrite=False, log=None):
        """把 .app 装进 Applications/ 并登记到 apps.json"""
        log = log or (lambda message: None)
        app_path = os.path.abspath(app_path)
        manifest = self.read_manifest(app_path)
        app_id = manifest["id"]
        target_dir = os.path.join(self.apps_dir, app_id)

        apps = self.load_apps()
        record = next((app for app in apps if app.get("id") == app_id), None)
        old_version = None
        if record and record.get("status") == "installed" and os.path.isdir(target_dir):
            old_version = str(record.get("version") or "") or None

        if old_version and not overwrite:
            if compare_versions(manifest["version"], old_version) <= 0:
                raise PackageError(
                    "%s 已经安装了 v%s，本次应用包是 v%s（要覆盖安装请显式指定覆盖）"
                    % (manifest["name"], old_version, manifest["version"])
                )

        backup = None
        if os.path.isdir(target_dir):
            backup = self._backup_app(app_id, old_version or "unknown", log)
            shutil.rmtree(target_dir, ignore_errors=True)
            if os.path.isdir(target_dir):
                raise PackageError("无法替换旧版本目录，应用可能正在运行：%s" % target_dir)

        os.makedirs(target_dir, exist_ok=True)
        log("安装 %s v%s ..." % (manifest["name"], manifest["version"]))
        if os.path.isdir(app_path):
            self._copy_tree(app_path, target_dir)
        else:
            entry_path = os.path.join(target_dir, *manifest["entry"].split("/"))
            os.makedirs(os.path.dirname(entry_path), exist_ok=True)
            with open(entry_path, "w", encoding="utf-8") as f:
                f.write(str(manifest.get("code") or ""))

        manifest_to_save = dict(manifest)
        manifest_to_save.pop("code", None)
        manifest_to_save["install_time"] = time.strftime("%Y-%m-%d %H:%M:%S")
        manifest_to_save["updated_at"] = manifest_to_save["install_time"]
        self._write_json(os.path.join(target_dir, MANIFEST_NAME), manifest_to_save)

        new_record = {
            "id": app_id,
            "name": manifest["name"],
            "description": manifest.get("description", ""),
            "version": manifest["version"],
            "size": human_size(dir_size(target_dir)),
            "icon": manifest.get("icon", "🧩"),
            "status": "installed",
            "path": target_dir,
            "type": "app",
            "entry": manifest["entry"],
            "author": manifest.get("author", ""),
            "install_time": manifest_to_save["install_time"],
            "updated_at": manifest_to_save["updated_at"],
            "embed": True,
            "embed_func": manifest.get("embed_func") or "create_ui",
            "embed_width": manifest.get("embed_width") or 820,
            "embed_height": manifest.get("embed_height") or 620,
        }
        if record is None:
            apps.append(new_record)
        else:
            record.update(new_record)
        self.save_apps(apps)
        log("已安装到：%s" % target_dir)
        return {"record": new_record, "backup": backup, "upgraded_from": old_version}

    def _copy_tree(self, source, target):
        for root, dirs, files in os.walk(source):
            dirs[:] = [d for d in dirs if d != "__pycache__" and not d.startswith(".")]
            relative = os.path.relpath(root, source)
            current_target = target if relative == "." else os.path.join(target, relative)
            os.makedirs(current_target, exist_ok=True)
            for name in files:
                if name.endswith(".pyc"):
                    continue
                shutil.copy2(os.path.join(root, name), os.path.join(current_target, name))

    def _backup_app(self, app_id, version, log=None):
        source = os.path.join(self.apps_dir, app_id)
        if not os.path.isdir(source):
            return None
        stamp = time.strftime("%Y%m%d-%H%M%S")
        name = "%s_v%s_%s" % (app_id, _safe_name(version, "unknown"), stamp)
        target = os.path.join(self.backup_dir, name)
        os.makedirs(self.backup_dir, exist_ok=True)
        shutil.copytree(source, target)
        self.last_backup = target
        if log:
            log("旧版本已备份：%s" % target)
        return target

    # -------------------------------------------------------------- 启动
    def build_launch_command(self, record):
        app_dir = self.app_directory(record)
        entry = str(record.get("entry") or "main.py")
        entry_path = entry if os.path.isabs(entry) else os.path.join(app_dir, *entry.split("/"))
        if not os.path.isfile(entry_path):
            raise PackageError("找不到启动文件：%s" % entry_path)
        ext = os.path.splitext(entry_path)[1].lower()
        if ext in (".py", ".pyw"):
            return [self.python_exe, entry_path], app_dir
        if ext in (".bat", ".cmd", ".exe"):
            return [entry_path], app_dir
        raise PackageError("不支持的启动文件类型：%s（支持 .py/.pyw/.bat/.cmd/.exe）" % ext)

    def launch(self, record):
        command, app_dir = self.build_launch_command(record)
        environment = dict(os.environ)
        environment["SOSO_APP_ID"] = str(record.get("id") or "")
        environment["SOSO_APP_DIR"] = app_dir
        environment.setdefault("PYTHONIOENCODING", "utf-8")
        return subprocess.Popen(command, cwd=app_dir, env=environment)

    # -------------------------------------------------------------- 更新包
    # ------------------------------------------------------ 开发者身份与签名
    def developer_path(self):
        """开发者名单和本机签名密钥都存在 system/developer.json"""
        return os.path.join(self.system_dir, DEVELOPER_FILE)

    # ------------------------------------------------------ 开发者文件夹
    def project_root_dir(self):
        r"""system_dir 是 <项目根>\C\system，项目根再往上两级"""
        return os.path.dirname(os.path.dirname(self.system_dir))

    def developer_dir(self):
        """.app / .aupd 的打包器和成品默认放 项目根/开发者"""
        path = os.path.join(self.project_root_dir(), DEVELOPER_SUBDIR)
        os.makedirs(path, exist_ok=True)
        return path

    def system_developer_dir(self):
        """.upd 系统更新包的打包器和成品默认放 项目根/系统开发者"""
        path = os.path.join(self.project_root_dir(), SYSTEM_DEVELOPER_SUBDIR)
        os.makedirs(path, exist_ok=True)
        return path

    def developer_config(self):
        default = {"owner": "", "developers": [], "secret": "", "note": ""}
        path = self.developer_path()
        if not os.path.isfile(path):
            return default
        try:
            data = self._read_json(path)
        except PackageError:
            return default
        if not isinstance(data, dict):
            return default
        default["owner"] = str(data.get("owner") or "")
        allowed = data.get("developers") or []
        default["developers"] = [str(name) for name in allowed] if isinstance(allowed, list) else []
        default["secret"] = str(data.get("secret") or "")
        default["note"] = str(data.get("note") or "")
        return default

    def developer_names(self):
        """当前允许打更新包的人"""
        config = self.developer_config()
        if config["developers"]:
            return list(config["developers"])
        return [config["owner"]] if config["owner"] else []

    def set_developers(self, owner=None, developers=None, note=None):
        """登记开发者，第一次登记时自动生成本机签名密钥"""
        config = self.developer_config()
        if owner is not None:
            config["owner"] = str(owner)
        if developers is not None:
            config["developers"] = [str(name) for name in developers]
        if note is not None:
            config["note"] = str(note)
        if not config["secret"]:
            config["secret"] = secrets.token_hex(16)
        self._write_json(self.developer_path(), config)
        return config

    def developer_secret(self):
        config = self.developer_config()
        if not config["secret"]:
            raise PackageError("这台 Soso OS 还没登记开发者，先运行：python soso_pkg.py init-developers --owner \"你的名字\"")
        return config["secret"]

    def packer_identity(self, developer=None):
        """这次打包用哪个身份：不在开发者名单里的人不让打"""
        config = self.developer_config()
        allowed = self.developer_names()
        if not allowed:
            raise PackageError("这台 Soso OS 还没登记开发者，先运行：python soso_pkg.py init-developers --owner \"你的名字\"")
        name = str(developer or "").strip() or config["owner"]
        if not name:
            raise PackageError("不知道该用哪个开发者身份打包，请加 --developer \"名字\"")
        if name not in allowed:
            raise PackageError("「%s」不是这台 Soso OS 登记过的开发者（%s），不能打更新包" % (name, "、".join(allowed)))
        return name

    def check_app_author(self, app_id, developer, author=None):
        """只有这个应用的作者本人才能发布它的 .aupd（没装过就用清单里的作者）"""
        record = self.find_record(app_id) or {}
        owner = str(record.get("author") or "").strip() or str(author or "").strip()
        if not owner:
            raise PackageError("「%s」没有记录作者，先给它的 app.json 补上 author 再打更新包" % app_id)
        if owner != developer:
            raise PackageError("「%s」的作者是 %s，你不是它的作者，不能发布它的更新包" % (app_id, owner))
        return owner

    def verify_update_author(self, app_id, meta):
        """应用更新包只看作者：这个包必须由应用作者本人发布，谁发的包都能装"""
        packed_by = str(meta.get("packed_by") or "").strip()
        if not packed_by:
            raise PackageError("这个应用更新包没写发布者（packed_by），装不了；请让应用作者用 soso_pkg.py 重新打包")
        record = self.find_record(app_id)
        if not record:
            return
        author = str(record.get("author") or "").strip()
        if not author:
            raise PackageError("本机这个应用没有记录作者，没法确认更新包是不是作者发的；先用作者打的 .app 装一遍")
        if packed_by != author:
            raise PackageError("「%s」的作者是 %s，这个更新包是「%s」发的：只有作者本人能发布它的更新包"
                               % (record.get("name") or app_id, author, packed_by))
        meta["packed_by"] = packed_by

    def verify_update_signature(self, kind, ident, version, meta):
        """装包前验签：没签名、签名不对、打包人不在名单，一律拒绝"""
        packed_by = str(meta.get("packed_by") or "").strip()
        signature = str(meta.get("signature") or "").strip()
        if not packed_by or not signature:
            raise PackageError("这个更新包没有开发者签名，装不了（只有本机登记过的开发者做的包才能装）")
        allowed = self.developer_names()
        if not allowed:
            raise PackageError("这台 Soso OS 还没登记开发者，装不了更新包（先运行 init-developers）")
        if packed_by not in allowed:
            raise PackageError("「%s」不是这台 Soso OS 的开发者，装不了这个更新包" % packed_by)
        if _sign_package(kind, ident, version, packed_by, self.developer_secret()) != signature:
            raise PackageError("更新包签名不对：这个包不是给这台 Soso OS 做的（可能被改过，或者在别的电脑上打的）")
        meta["packed_by"] = packed_by
        meta["signature"] = signature
        return packed_by

    def read_update(self, upd_path):
        """读取 .upd 更新包，返回清单、文件列表和临时目录"""
        upd_path = os.path.abspath(upd_path)
        if not os.path.exists(upd_path):
            raise PackageError("找不到更新包：%s" % upd_path)
        if os.path.isfile(upd_path) and upd_path.lower().endswith(UPD_EXT):
            raise PackageError("这是系统更新包（.upd），不能用来更新应用；应用更新包请用 .aupd")
        tmp_dir = None
        if os.path.isdir(upd_path):
            root = upd_path
        else:
            if not zipfile.is_zipfile(upd_path):
                raise PackageError("不是有效的 .aupd 应用更新包（需要 ZIP 格式）：%s" % os.path.basename(upd_path))
            tmp_dir = tempfile.mkdtemp(prefix="soso_upd_")
            try:
                self._safe_extract(upd_path, tmp_dir)
            except Exception:
                self._cleanup(tmp_dir)
                raise
            root = tmp_dir

        try:
            meta_file = self._find_meta_file(root)
            if not meta_file:
                raise PackageError("更新包里缺少 %s，无法识别这个更新包" % UPDATE_NAME)
            meta = self._read_json(meta_file)
            if not isinstance(meta, dict):
                raise PackageError("%s 格式不正确，应该是 JSON 对象" % UPDATE_NAME)
            app_id = str(meta.get("id") or "").strip()
            if not app_id:
                if str(meta.get("system_version") or "").strip():
                    raise PackageError("这是系统更新包（.upd），请用「系统更新」安装，或者改名为 .aupd 并补上 id 字段")
                raise PackageError("%s 里的 id 字段缺失（应用更新包必须写 id）" % UPDATE_NAME)
            if not ID_PATTERN.match(app_id):
                raise PackageError("%s 里的 id 不合法：%s" % (UPDATE_NAME, app_id))
            version = str(meta.get("version") or "").strip()
            if not version:
                raise PackageError("%s 缺少 version 字段（新版本号）" % UPDATE_NAME)

            payload_root = os.path.dirname(meta_file)
            payload_dir = os.path.join(payload_root, "payload")
            if not os.path.isdir(payload_dir):
                payload_dir = None
            files = self._collect_update_files(meta, payload_root, payload_dir)
            if not files:
                raise PackageError("更新包里没有任何可覆盖的文件")

            meta["id"] = app_id
            meta["version"] = version
            meta["name"] = str(meta.get("name") or app_id)
            meta["note"] = str(meta.get("note") or "")
            self.verify_update_author(app_id, meta)
            return {
                "path": upd_path,
                "meta": meta,
                "root": payload_root,
                "payload_dir": payload_dir,
                "files": files,
                "tmp_dir": tmp_dir,
            }
        except Exception:
            self._cleanup(tmp_dir)
            raise

    def _find_meta_file(self, root):
        direct = os.path.join(root, UPDATE_NAME)
        if os.path.isfile(direct):
            return direct
        entries = [e for e in os.listdir(root) if os.path.isdir(os.path.join(root, e))]
        if len(entries) == 1:
            nested = os.path.join(root, entries[0], UPDATE_NAME)
            if os.path.isfile(nested):
                return nested
        for current, _dirs, files in os.walk(root):
            if UPDATE_NAME in files:
                return os.path.join(current, UPDATE_NAME)
        return None

    def _collect_update_files(self, meta, root, payload_dir):
        listed = meta.get("files")
        if listed:
            result = []
            for item in listed:
                relative = str(item).replace("\\", "/").strip().lstrip("/")
                if not relative or ".." in relative.split("/"):
                    raise PackageError("更新包里的文件路径不合法：%s" % item)
                source = self._locate_payload_file(root, payload_dir, relative)
                if source is None:
                    raise PackageError("更新包里缺少文件：%s" % item)
                result.append((source, relative))
            return result

        base = payload_dir or root
        result = []
        for current, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for name in files:
                if name == UPDATE_NAME:
                    continue
                source = os.path.join(current, name)
                relative = os.path.relpath(source, base).replace("\\", "/")
                if ".." in relative.split("/"):
                    continue
                result.append((source, relative))
        return result

    def _locate_payload_file(self, root, payload_dir, relative):
        candidates = []
        if payload_dir:
            candidates.append(os.path.join(payload_dir, *relative.split("/")))
        candidates.append(os.path.join(root, *relative.split("/")))
        for candidate in candidates:
            if os.path.isfile(candidate):
                return candidate
        return None

    def _safe_extract(self, zip_path, out_dir):
        out_abs = os.path.abspath(out_dir)
        with zipfile.ZipFile(zip_path) as archive:
            for member in archive.infolist():
                name = member.filename.replace("\\", "/")
                if name.startswith("/") or re.match(r"^[A-Za-z]:", name) or ".." in name.split("/"):
                    raise PackageError("更新包里含有不安全的路径：%s" % member.filename)
                target = os.path.abspath(os.path.join(out_abs, *name.split("/")))
                if not (target == out_abs or target.startswith(out_abs + os.sep)):
                    raise PackageError("更新包解压路径越界：%s" % member.filename)
            archive.extractall(out_abs)

    def apply_update(self, upd_path, log=None):
        """应用 .aupd 应用更新包：校验版本 → 备份 → 覆盖 → 回写版本号"""
        log = log or (lambda message: None)
        package = self.read_update(upd_path)
        try:
            meta = package["meta"]
            app_id = meta["id"]
            apps = self.load_apps()
            record = next((app for app in apps if app.get("id") == app_id), None)
            app_dir = self.app_directory(record) if record else os.path.join(self.apps_dir, app_id)
            if not os.path.isdir(app_dir):
                raise PackageError("还没有安装这个应用（%s），请先安装它对应的 .app 应用包" % app_id)

            self.verify_update_author(app_id, meta)

            old_version = str((record or {}).get("version") or "")
            if old_version and compare_versions(meta["version"], old_version) <= 0:
                raise PackageError("已经是最新版本 v%s，这个更新包（v%s）不需要再装了" % (old_version, meta["version"]))

            payload_manifest = self._locate_payload_file(package["root"], package["payload_dir"], MANIFEST_NAME)
            if payload_manifest:
                try:
                    new_manifest = self._read_json(payload_manifest)
                except PackageError:
                    new_manifest = None
                if isinstance(new_manifest, dict):
                    new_author = str(new_manifest.get("author") or "").strip()
                    old_author = str((record or {}).get("author") or "").strip()
                    if new_author and old_author and new_author != old_author:
                        raise PackageError("更新包把作者改成了 %s（原来是 %s），不能这样改" % (new_author, old_author))

            log("准备更新 %s：v%s → v%s" % (meta["name"], old_version or "?", meta["version"]))
            backup = self._backup_app(app_id, old_version or "unknown", log)
            app_dir_abs = os.path.abspath(app_dir)
            copied = 0
            for source, relative in package["files"]:
                destination = os.path.abspath(os.path.join(app_dir_abs, *relative.split("/")))
                if not (destination == app_dir_abs or destination.startswith(app_dir_abs + os.sep)):
                    raise PackageError("更新包试图写入应用目录以外的文件：%s" % relative)
                os.makedirs(os.path.dirname(destination) or app_dir_abs, exist_ok=True)
                shutil.copy2(source, destination)
                copied += 1
                log("覆盖：%s" % relative)

            manifest_file = os.path.join(app_dir_abs, MANIFEST_NAME)
            if os.path.isfile(manifest_file):
                try:
                    manifest = self._read_json(manifest_file)
                except PackageError:
                    manifest = None
                if isinstance(manifest, dict):
                    manifest["version"] = meta["version"]
                    manifest["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
                    if meta.get("note"):
                        manifest["last_update_note"] = meta["note"]
                    manifest["last_update_package"] = os.path.basename(package["path"])
                    self._write_json(manifest_file, manifest)

            stamp = time.strftime("%Y-%m-%d %H:%M:%S")
            if record is None:
                record = {
                    "id": app_id,
                    "name": meta["name"],
                    "description": "",
                    "icon": "🧩",
                    "type": "app",
                    "entry": "main.py",
                    "author": "",
                }
                apps.append(record)
            record["name"] = meta["name"] or record.get("name")
            record["version"] = meta["version"]
            record["status"] = "installed"
            record["path"] = app_dir_abs
            record["type"] = "app"
            record["size"] = human_size(dir_size(app_dir_abs))
            record["updated_at"] = stamp
            try:
                installed_manifest = self.read_manifest(app_dir_abs)
            except PackageError:
                installed_manifest = None
            if installed_manifest:
                record["embed"] = True
                record["embed_func"] = installed_manifest.get("embed_func") or "create_ui"
                record["embed_width"] = installed_manifest.get("embed_width") or 820
                record["embed_height"] = installed_manifest.get("embed_height") or 620
            self.save_apps(apps)

            log("更新完成，共覆盖 %d 个文件" % copied)
            return {
                "id": app_id,
                "name": record["name"],
                "old_version": old_version,
                "new_version": meta["version"],
                "backup": backup,
                "files": copied,
            }
        finally:
            self._cleanup(package.get("tmp_dir"))

    # -------------------------------------------------------------- 系统更新
    def system_version(self):
        """当前系统版本（记在 system/system_version.json，没有就当作 3.1）"""
        version_file = os.path.join(self.system_dir, SYSTEM_VERSION_FILE)
        if os.path.isfile(version_file):
            try:
                data = self._read_json(version_file)
            except PackageError:
                data = None
            if isinstance(data, dict) and str(data.get("version") or "").strip():
                return str(data["version"]).strip()
        return SYSTEM_VERSION_DEFAULT

    def read_system_update(self, upd_path):
        """读取 .upd 系统更新包：只允许覆盖 system 目录里的程序文件"""
        upd_path = os.path.abspath(upd_path)
        if not os.path.exists(upd_path):
            raise PackageError("找不到系统更新包：%s" % upd_path)
        if os.path.isfile(upd_path) and upd_path.lower().endswith(AUPD_EXT):
            raise PackageError("这是应用更新包（.aupd），只能用来更新某个应用；系统更新包要用 .upd")
        tmp_dir = None
        if os.path.isdir(upd_path):
            root = upd_path
        else:
            if not zipfile.is_zipfile(upd_path):
                raise PackageError("不是有效的 .upd 系统更新包（需要 ZIP 格式）：%s" % os.path.basename(upd_path))
            tmp_dir = tempfile.mkdtemp(prefix="soso_sysupd_")
            try:
                self._safe_extract(upd_path, tmp_dir)
            except Exception:
                self._cleanup(tmp_dir)
                raise
            root = tmp_dir

        try:
            meta_file = self._find_meta_file(root)
            if not meta_file:
                raise PackageError("系统更新包里缺少 %s，无法识别这个更新包" % UPDATE_NAME)
            meta = self._read_json(meta_file)
            if not isinstance(meta, dict):
                raise PackageError("%s 格式不正确，应该是 JSON 对象" % UPDATE_NAME)
            version = str(meta.get("system_version") or meta.get("version") or "").strip()
            if not version:
                if str(meta.get("id") or "").strip():
                    raise PackageError("这像是应用更新包（有 id 字段），请改用 .aupd 安装")
                raise PackageError("%s 缺少 system_version 字段（新系统版本号）" % UPDATE_NAME)

            payload_root = os.path.dirname(meta_file)
            payload_dir = os.path.join(payload_root, "payload")
            if not os.path.isdir(payload_dir):
                payload_dir = None
            files = self._collect_update_files(meta, payload_root, payload_dir)
            if not files:
                raise PackageError("系统更新包里没有任何文件")
            checked = []
            for source, relative in files:
                self._check_system_target(relative)
                checked.append((source, relative))

            meta["system_version"] = version
            meta["name"] = str(meta.get("name") or ("Soso OS %s 系统更新" % version))
            meta["note"] = str(meta.get("note") or "")
            self.verify_update_signature("upd", "system", version, meta)
            return {
                "path": upd_path,
                "meta": meta,
                "root": payload_root,
                "payload_dir": payload_dir,
                "files": checked,
                "tmp_dir": tmp_dir,
            }
        except Exception:
            self._cleanup(tmp_dir)
            raise

    def _check_system_target(self, relative):
        """系统更新包里的路径只能是 system 目录下的普通文件"""
        parts = relative.replace("\\", "/").split("/")
        if any(part in ("", ".", "..") for part in parts):
            raise PackageError("系统更新包里有不安全的路径：%s" % relative)
        if re.match(r"^[A-Za-z]:", relative) or relative.startswith("/"):
            raise PackageError("系统更新包里不能用绝对路径：%s" % relative)
        if parts[0].lower() in (APPS_SUBDIR.lower(), BACKUP_SUBDIR.lower(), "__pycache__"):
            raise PackageError("系统更新包不能覆盖 %s（那是已安装应用或备份）" % relative)
        if len(parts) == 1 and parts[0].lower() in ("users.json", "apps.json", SYSTEM_VERSION_FILE.lower()):
            raise PackageError("系统更新包不能覆盖 %s（那是用户数据和系统版本记录）" % relative)

    def apply_system_update(self, upd_path, log=None):
        """应用 .upd 系统更新包：校验版本 → 备份要覆盖的文件 → 覆盖 → 记录新版本"""
        log = log or (lambda message: None)
        package = self.read_system_update(upd_path)
        try:
            meta = package["meta"]
            new_version = meta["system_version"]
            old_version = self.system_version()
            if compare_versions(new_version, old_version) <= 0:
                raise PackageError("系统已经是 v%s，这个更新包（v%s）不用再装" % (old_version, new_version))

            stamp = time.strftime("%Y%m%d-%H%M%S")
            backup_dir = os.path.join(self.backup_dir,
                                      "system_v%s_%s" % (_safe_name(old_version, "unknown"), stamp))
            system_abs = os.path.abspath(self.system_dir)
            replaced, created = [], []
            for source, relative in package["files"]:
                destination = os.path.abspath(os.path.join(system_abs, *relative.split("/")))
                if not destination.startswith(system_abs + os.sep):
                    raise PackageError("系统更新包试图写入系统目录以外的文件：%s" % relative)
                if os.path.isfile(destination):
                    backup_path = os.path.join(backup_dir, *relative.split("/"))
                    os.makedirs(os.path.dirname(backup_path) or backup_dir, exist_ok=True)
                    shutil.copy2(destination, backup_path)
                    replaced.append(relative)
                else:
                    created.append(relative)
                os.makedirs(os.path.dirname(destination) or system_abs, exist_ok=True)
                shutil.copy2(source, destination)
                log("覆盖：%s" % relative)

            self._write_json(os.path.join(system_abs, SYSTEM_VERSION_FILE), {
                "version": new_version,
                "previous_version": old_version,
                "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "note": meta.get("note", ""),
                "package": os.path.basename(package["path"]),
            })
            log("系统更新完成：v%s → v%s（覆盖 %d 个，新增 %d 个）"
                % (old_version, new_version, len(replaced), len(created)))
            return {
                "name": meta["name"],
                "old_version": old_version,
                "new_version": new_version,
                "backup": backup_dir if replaced else "",
                "files": len(replaced) + len(created),
                "replaced": replaced,
                "created": created,
                "restart_required": True,
            }
        finally:
            self._cleanup(package.get("tmp_dir"))

    def pack_system_update(self, source_dir, out_path=None, version=None, note="", log=None, developer=None):
        """把一个像 system 目录的文件夹打成 .upd 系统更新包（跳过应用、备份和用户数据）"""
        log = log or (lambda message: None)
        source_dir = os.path.abspath(source_dir)
        if not os.path.isdir(source_dir):
            raise PackageError("打包目录不存在：%s" % source_dir)
        new_version = str(version or bump_version(self.system_version()))
        developer = self.packer_identity(developer)
        skip_top = (APPS_SUBDIR.lower(), BACKUP_SUBDIR.lower(), "__pycache__")
        skip_names = {"users.json", "apps.json", SYSTEM_VERSION_FILE.lower(), UPDATE_NAME.lower(), "debug.log"}
        files = []
        for current, dirs, names in os.walk(source_dir):
            relative_dir = os.path.relpath(current, source_dir).replace("\\", "/")
            dirs[:] = [d for d in dirs
                       if d != "__pycache__" and not d.startswith(".")
                       and not (relative_dir == "." and d.lower() in skip_top)]
            for name in names:
                if name.lower() in skip_names or name.endswith(".pyc") or ".bak-" in name:
                    continue
                relative = os.path.relpath(os.path.join(current, name), source_dir).replace("\\", "/")
                files.append(relative)
        files.sort()
        if not files:
            raise PackageError("这个目录里没有可以打包的文件")

        meta = {
            "kind": "system",
            "name": "Soso OS %s 系统更新" % new_version,
            "system_version": new_version,
            "note": note,
            "packed_by": developer,
            "files": files,
        }
        meta["signature"] = _sign_package("upd", "system", new_version, developer, self.developer_secret())
        if not out_path:
            out_path = os.path.join(self.system_developer_dir(), "SosoOS-%s%s" % (new_version, UPD_EXT))
        out_dir = os.path.dirname(os.path.abspath(out_path))
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr(UPDATE_NAME, json.dumps(meta, ensure_ascii=False, indent=2))
            for relative in files:
                archive.write(os.path.join(source_dir, *relative.split("/")), relative)
        meta["path"] = out_path
        log("已生成系统更新包：%s（v%s，%d 个文件，开发者 %s）" % (out_path, new_version, len(files), developer))
        return meta

    def uninstall(self, app_id, remove_files=True):
        apps = self.load_apps()
        app_dir = os.path.join(self.apps_dir, str(app_id))
        if remove_files and os.path.isdir(app_dir):
            shutil.rmtree(app_dir, ignore_errors=True)
        for app in apps:
            if app.get("id") == app_id:
                app["status"] = "not_installed"
                app["path"] = ""
        self.save_apps(apps)

    def close_update(self, package):
        """释放 read_update 留下的临时目录"""
        if package:
            self._cleanup(package.get("tmp_dir"))

    def _cleanup(self, tmp_dir):
        if tmp_dir and os.path.isdir(tmp_dir):
            shutil.rmtree(tmp_dir, ignore_errors=True)

    # -------------------------------------------------------------- 打应用包
    def pack_app(self, source_dir, out_path=None, app_id=None, log=None):
        """把一份应用源目录打成 .app（强制内嵌），默认放到 项目根/开发者"""
        log = log or (lambda message: None)
        source_dir = os.path.abspath(source_dir)
        if not os.path.isdir(source_dir):
            raise PackageError("应用源目录不存在：%s" % source_dir)
        manifest = self.read_manifest(source_dir)
        if app_id:
            wanted = str(app_id).strip()
            if not ID_PATTERN.match(wanted):
                raise PackageError("应用 id 不合法：%s（只能包含字母、数字、下划线、短横线）" % wanted)
            manifest["id"] = wanted
        target = os.path.abspath(out_path or os.path.join(self.developer_dir(), manifest["id"] + APP_EXT))
        if os.path.isfile(target):
            os.remove(target)
        elif os.path.isdir(target):
            shutil.rmtree(target, ignore_errors=True)
        self._copy_tree(source_dir, target)
        manifest_to_save = dict(manifest)
        manifest_to_save.pop("code", None)
        manifest_to_save["embed"] = True
        self._write_json(os.path.join(target, MANIFEST_NAME), manifest_to_save)
        self.read_manifest(target)
        log("已生成应用包：%s（%s v%s，强制内嵌）" % (target, manifest["name"], manifest["version"]))
        return {"path": target, "manifest": manifest_to_save}

    # -------------------------------------------------------------- 打更新包
    def pack_update(self, app_dir, out_path=None, version=None, note="", log=None, developer=None):
        """把一份新版应用目录打包成 .aupd 应用更新包"""
        log = log or (lambda message: None)
        app_dir = os.path.abspath(app_dir)
        manifest = self.read_manifest(app_dir)
        new_version = str(version or bump_version(manifest.get("version", "1.0")))
        developer = self.packer_identity(developer)
        self.check_app_author(manifest["id"], developer, manifest.get("author"))

        files = []
        for current, dirs, names in os.walk(app_dir):
            dirs[:] = [d for d in dirs if d != "__pycache__" and not d.startswith(".")]
            for name in names:
                if name.endswith(".pyc"):
                    continue
                relative = os.path.relpath(os.path.join(current, name), app_dir).replace("\\", "/")
                files.append(relative)
        files.sort()

        meta = {
            "kind": "app",
            "id": manifest["id"],
            "name": manifest["name"],
            "version": new_version,
            "note": note,
            "packed_by": developer,
            "files": files,
        }
        if not out_path:
            out_path = os.path.join(self.developer_dir(), "%s-%s%s" % (manifest["id"], new_version, AUPD_EXT))
        out_dir = os.path.dirname(os.path.abspath(out_path))
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr(UPDATE_NAME, json.dumps(meta, ensure_ascii=False, indent=2))
            for relative in files:
                source = os.path.join(app_dir, *relative.split("/"))
                if relative == MANIFEST_NAME:
                    payload = dict(manifest)
                    payload.pop("code", None)
                    payload["version"] = new_version
                    payload["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
                    if note:
                        payload["last_update_note"] = note
                    archive.writestr(relative, json.dumps(payload, ensure_ascii=False, indent=2))
                else:
                    archive.write(source, relative)
        meta["path"] = out_path
        log("已生成应用更新包：%s（%s v%s，%d 个文件，开发者 %s）"
            % (out_path, manifest["name"], new_version, len(files), developer))
        return meta


# ------------------------------------------------------------------ 命令行
def _print_records(manager, as_json=False):
    records = manager.installed_apps()
    if as_json:
        print(json.dumps(records, ensure_ascii=False, indent=2))
        return
    if not records:
        print("还没有安装任何 .app 应用包")
        return
    print("%-14s %-16s %-8s %-10s %s" % ("ID", "名称", "版本", "大小", "路径"))
    for record in records:
        print(
            "%-14s %-16s %-8s %-10s %s"
            % (
                record.get("id", ""),
                record.get("name", ""),
                "v" + str(record.get("version", "?")),
                record.get("size", ""),
                record.get("path", ""),
            )
        )


def main(argv):
    args = list(argv)
    system_dir = os.path.dirname(os.path.abspath(__file__))
    if "--system-dir" in args:
        index = args.index("--system-dir")
        if index + 1 >= len(args):
            print("--system-dir 后面要跟目录", file=sys.stderr)
            return 2
        system_dir = os.path.abspath(args[index + 1])
        del args[index : index + 2]

    if not args or args[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0

    command = args[0].lower()
    manager = PackageManager(system_dir)
    try:
        if command == "list":
            _print_records(manager, "--json" in args)
            return 0

        if command == "install":
            if len(args) < 2:
                print("用法：python soso_pkg.py install \"xxx.app\"", file=sys.stderr)
                return 2
            result = manager.install_app(args[1], overwrite="--force" in args, log=lambda m: print(m))
            print(json.dumps(result["record"], ensure_ascii=False, indent=2))
            return 0

        if command == "update":
            if len(args) < 2:
                print("用法：python soso_pkg.py update \"xxx.aupd\"（应用更新包）", file=sys.stderr)
                return 2
            result = manager.apply_update(args[1], log=lambda m: print(m))
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0

        if command in ("update-system", "system-update"):
            if len(args) < 2:
                print("用法：python soso_pkg.py update-system \"xxx.upd\"（系统更新包）", file=sys.stderr)
                return 2
            result = manager.apply_system_update(args[1], log=lambda m: print(m))
            print(json.dumps(result, ensure_ascii=False, indent=2))
            print("重启 Soso OS 后生效")
            return 0

        if command == "uninstall":
            if len(args) < 2:
                print("用法：python soso_pkg.py uninstall <id>", file=sys.stderr)
                return 2
            manager.uninstall(args[1])
            print("已卸载：%s" % args[1])
            return 0

        if command == "open":
            if len(args) < 2:
                print("用法：python soso_pkg.py open <id>", file=sys.stderr)
                return 2
            record = manager.find_record(args[1])
            if not record:
                print("找不到应用：%s" % args[1], file=sys.stderr)
                return 1
            process = manager.launch(record)
            print("已启动 PID %s" % process.pid)
            return 0

        if command == "init-developers":
            owner = args[args.index("--owner") + 1] if "--owner" in args else None
            developers = None
            if "--developers" in args:
                developers = [name.strip() for name in args[args.index("--developers") + 1].split(",") if name.strip()]
            if not owner and not developers:
                print("用法：python soso_pkg.py init-developers --owner \"你的名字\" [--developers \"名字1,名字2\"]",
                      file=sys.stderr)
                return 2
            config = manager.set_developers(owner=owner, developers=developers)
            print("开发者已登记：" + "、".join(manager.developer_names()))
            print("本机签名密钥已生成（developer.json），别人在这台电脑外打的包装不进来")
            return 0

        if command == "developers":
            config = manager.developer_config()
            print("系统主人：%s" % (config["owner"] or "（未登记）"))
            print("开发者：%s" % ("、".join(manager.developer_names()) or "（未登记）"))
            print("签名密钥：%s" % ("已生成" if config["secret"] else "（未生成，第一次打包时自动生成）"))
            print("配置文件：%s" % manager.developer_path())
            return 0

        if command in ("pack-app", "packapp", "build-app"):
            if len(args) < 2:
                print("用法：python soso_pkg.py pack-app 「应用源目录」 [输出.app] [--id 新id]",
                      file=sys.stderr)
                return 2
            out = args[2] if len(args) > 2 and not args[2].startswith("--") else None
            new_id = args[args.index("--id") + 1] if "--id" in args else None
            result = manager.pack_app(args[1], out, app_id=new_id, log=lambda m: print(m))
            print(result["path"])
            return 0

        if command == "pack":
            if len(args) < 2:
                print("用法：python soso_pkg.py pack 「应用目录」 [输出.aupd] [--version 1.1] [--note 说明] [--developer 名字]",
                      file=sys.stderr)
                return 2
            version = None
            note = ""
            if "--version" in args:
                version = args[args.index("--version") + 1]
            if "--note" in args:
                note = args[args.index("--note") + 1]
            developer = args[args.index("--developer") + 1] if "--developer" in args else None
            pack_out = args[2] if len(args) > 2 and not args[2].startswith("--") else None
            manager.pack_update(args[1], pack_out, version=version, note=note, developer=developer,
                                log=lambda m: print(m))
            return 0

        if command == "pack-system":
            if len(args) < 2:
                print("用法：python soso_pkg.py pack-system 「system 目录」 [输出.upd] [--version 3.1.1] [--note 说明] [--developer 名字]",
                      file=sys.stderr)
                return 2
            version = None
            note = ""
            if "--version" in args:
                version = args[args.index("--version") + 1]
            if "--note" in args:
                note = args[args.index("--note") + 1]
            developer = args[args.index("--developer") + 1] if "--developer" in args else None
            upd_out = args[2] if len(args) > 2 and not args[2].startswith("--") else None
            manager.pack_system_update(args[1], upd_out, version=version, note=note, developer=developer,
                                       log=lambda m: print(m))
            return 0

        print("未知命令：%s（可用：list/install/update/update-system/uninstall/open/pack/pack-system/"
              "init-developers/developers）" % command,
              file=sys.stderr)
        return 2
    except PackageError as error:
        print("失败：%s" % error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
