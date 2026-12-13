import os
import time
import random
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import threading
import shutil
import subprocess
import json
from PIL import Image, ImageTk

# 尝试导入psutil库以获取系统资源使用情况
try:
    import psutil
    has_psutil = True
except ImportError:
    has_psutil = False
    print("psutil库未安装，任务管理器将显示模拟数据")
    print("提示: 可以通过运行 'pip install psutil' 来安装完整的系统资源监控功能")

try:
    import pygame
    has_pygame = True
except ImportError:
    has_pygame = False
    print("pygame库未安装，视频和音乐播放器将显示模拟界面")
    print("提示: 可以通过运行 'pip install pygame' 来安装完整的媒体播放功能")

# 获取当前文件所在目录
current_dir = os.path.dirname(os.path.abspath(__file__))
# 项目根目录
project_root = os.path.abspath(os.path.join(current_dir, "..", ".."))
# 用户数据文件路径
users_file = os.path.join(current_dir, "users.json")

# 尝试导入tkinterweb库
try:
    from tkinterweb import HtmlFrame
    has_tkinterweb = True
except ImportError:
    has_tkinterweb = False
    print("tkinterweb库未安装，浏览器将显示模拟界面")
    print("提示: 可以通过运行 'pip install tkinterweb' 来安装完整的浏览器功能")

# 初始化默认用户数据
def init_users():
    default_users = [
        {"username": "soso", "password": "123456", "fullname": "Soso User", "desktop_path": os.path.join(project_root, "C", "Users", "soso", "Desktop")},
        {"username": "admin", "password": "admin123", "fullname": "Administrator", "desktop_path": os.path.join(project_root, "C", "Users", "admin", "Desktop")}
    ]
    
    # 确保用户目录存在
    for user in default_users:
        os.makedirs(user["desktop_path"], exist_ok=True)
    
    # 保存用户数据
    with open(users_file, 'w', encoding='utf-8') as f:
        json.dump(default_users, f, ensure_ascii=False, indent=2)

# 加载用户数据
def load_users():
    if not os.path.exists(users_file):
        init_users()
    
    with open(users_file, 'r', encoding='utf-8') as f:
        return json.load(f)

# 保存用户数据
def save_users(users):
    with open(users_file, 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

# 书签和历史记录文件路径
bookmarks_file = os.path.join(current_dir, "bookmarks.json")
history_file = os.path.join(current_dir, "history.json")

# 初始化默认书签
def init_bookmarks():
    default_bookmarks = [
        {"name": "Google", "url": "https://www.google.com"},
        {"name": "百度", "url": "https://www.baidu.com"},
        {"name": "必应", "url": "https://www.bing.com"},
        {"name": "GitHub", "url": "https://www.github.com"}
    ]
    with open(bookmarks_file, 'w', encoding='utf-8') as f:
        json.dump(default_bookmarks, f, ensure_ascii=False, indent=2)

# 加载书签
def load_bookmarks():
    if not os.path.exists(bookmarks_file):
        init_bookmarks()
    with open(bookmarks_file, 'r', encoding='utf-8') as f:
        return json.load(f)

# 保存书签
def save_bookmarks(bookmarks):
    with open(bookmarks_file, 'w', encoding='utf-8') as f:
        json.dump(bookmarks, f, ensure_ascii=False, indent=2)

# 初始化历史记录
def init_history():
    with open(history_file, 'w', encoding='utf-8') as f:
        json.dump([], f, ensure_ascii=False, indent=2)

# 加载历史记录
def load_history():
    if not os.path.exists(history_file):
        init_history()
    with open(history_file, 'r', encoding='utf-8') as f:
        return json.load(f)

# 保存历史记录
def save_history(history):
    # 只保留最近100条历史记录
    history = history[-100:]
    with open(history_file, 'w', encoding='utf-8') as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

# 添加历史记录
def add_history(url):
    history = load_history()
    # 移除重复的历史记录
    history = [item for item in history if item["url"] != url]
    # 添加新的历史记录
    history.append({"url": url, "time": time.strftime("%Y-%m-%d %H:%M:%S")})
    save_history(history)

# 设置文件路径
settings_file = os.path.join(current_dir, "settings.json")

# 初始化默认设置
def init_settings():
    default_settings = {
        "theme": "dark",  # dark, light
        "wallpaper": "default",  # default, custom
        "custom_wallpaper": "",
        "font_size": 12,
        "auto_start": True,
        "show_taskbar": True,
        "show_desktop_icons": True
    }
    with open(settings_file, 'w', encoding='utf-8') as f:
        json.dump(default_settings, f, ensure_ascii=False, indent=2)

# 加载设置
def load_settings():
    if not os.path.exists(settings_file):
        init_settings()
    with open(settings_file, 'r', encoding='utf-8') as f:
        return json.load(f)

# 保存设置
def save_settings(settings):
    with open(settings_file, 'w', encoding='utf-8') as f:
        json.dump(settings, f, ensure_ascii=False, indent=2)

# 应用商店数据文件路径
apps_file = os.path.join(current_dir, "apps.json")

# 初始化默认应用
def init_apps():
    default_apps = [
        {
            "id": "calculator",
            "name": "计算器",
            "description": "一个简单的计算器应用",
            "version": "1.0",
            "size": "1.2 MB",
            "icon": "🧮",
            "status": "installed",
            "path": ""
        },
        {
            "id": "paint",
            "name": "画图",
            "description": "一个简单的画图工具",
            "version": "1.0",
            "size": "2.5 MB",
            "icon": "🎨",
            "status": "not_installed",
            "path": ""
        },
        {
            "id": "music",
            "name": "音乐播放器",
            "description": "一个简单的音乐播放器",
            "version": "1.0",
            "size": "3.0 MB",
            "icon": "🎵",
            "status": "not_installed",
            "path": ""
        },
        {
            "id": "video",
            "name": "视频播放器",
            "description": "一个简单的视频播放器",
            "version": "1.0",
            "size": "4.5 MB",
            "icon": "🎬",
            "status": "not_installed",
            "path": ""
        },
        {
            "id": "weather",
            "name": "天气",
            "description": "显示当前天气信息",
            "version": "1.0",
            "size": "1.8 MB",
            "icon": "🌤️",
            "status": "not_installed",
            "path": ""
        }
    ]
    with open(apps_file, 'w', encoding='utf-8') as f:
        json.dump(default_apps, f, ensure_ascii=False, indent=2)

# 加载应用数据
def load_apps():
    if not os.path.exists(apps_file):
        init_apps()
    with open(apps_file, 'r', encoding='utf-8') as f:
        return json.load(f)

# 保存应用数据
def save_apps(apps):
    with open(apps_file, 'w', encoding='utf-8') as f:
        json.dump(apps, f, ensure_ascii=False, indent=2)

class SosoOS:
    def __init__(self, root):
        self.root = root
        self.root.title("Soso OS")
        
        # 加载设置
        self.settings = load_settings()
        
        # 根据设置设置主题
        if self.settings["theme"] == "dark":
            self.root.configure(bg="#0f0f0f")
        else:
            self.root.configure(bg="#f8f9fa")
        
        # 全屏模式
        self.root.attributes('-fullscreen', True)
        self.root.bind('<Escape>', lambda e: self.root.attributes('-fullscreen', False))
        self.root.bind('<F11>', lambda e: self.root.attributes('-fullscreen', not self.root.attributes('-fullscreen')))
        
        # 获取屏幕尺寸
        self.screen_width = self.root.winfo_screenwidth()
        self.screen_height = self.root.winfo_screenheight()
        
        # 运行标志
        self.running = True
        
        # 复制粘贴功能
        self.copied_items = []
        
        # 窗口计数器
        self.window_counter = 0
        
        # 当前用户信息
        self.current_user = None
        self.desktop_path = None
        
        # 文件管理器相关变量
        self.path_var = None
        self.search_var = None
        self.file_list = None
        self.file_context_menu = None
        
        # 通知相关
        self.notifications = []
        self.notification_counter = 0
        self.notification_positions = []
        self.notification_center = None
        
        # 显示登录界面
        self.show_login_screen()
    
    def update_time(self):
        if not self.running:
            return
        try:
            if self.time_label.winfo_exists():
                current_time = time.strftime("%H:%M:%S")
                self.time_label.config(text=current_time)
                self.root.after(1000, self.update_time)
        except (tk.TclError, AttributeError):
            self.running = False
    
    def init_desktop_icons(self):
        # 加载文件夹图标
        folder_icon_path = os.path.join(current_dir, "tb", "wjj tb.png")
        try:
            self.folder_icon_image = Image.open(folder_icon_path)
            self.folder_icon_image = self.folder_icon_image.resize((64, 64), Image.Resampling.LANCZOS)
            self.folder_icon_photo = ImageTk.PhotoImage(self.folder_icon_image)
        except Exception as e:
            print(f"加载文件夹图标失败: {e}")
            icon_path = os.path.join(current_dir, "tb", "soso tb.png")
            try:
                self.folder_icon_image = Image.open(icon_path)
                self.folder_icon_image = self.folder_icon_image.resize((64, 64), Image.Resampling.LANCZOS)
                self.folder_icon_photo = ImageTk.PhotoImage(self.folder_icon_image)
            except Exception as e:
                print(f"加载默认图标失败: {e}")
                return
        
        # 创建桌面图标函数
        def create_desktop_icon(image, text, command, x, y):
            # 根据主题设置背景颜色
            bg_color = "#0f0f0f" if self.settings["theme"] == "dark" else "#f8f9fa"
            fg_color = "white" if self.settings["theme"] == "dark" else "#000000"
            
            icon = tk.Button(self.desktop, image=image, text=text, 
                            compound="top", bg=bg_color, fg=fg_color, relief="flat",
                            activebackground="#333333" if self.settings["theme"] == "dark" else "#e0e0e0", 
                            font=("Segoe UI", 10), command=command)
            icon.place(x=x, y=y, width=80, height=100)
            
            # 添加悬停效果：图标放大和背景高亮
            def on_hover(event):
                # 放大图标
                icon.config(font=("Segoe UI", 10, "bold"))
                # 稍微移动图标位置，使其看起来更突出
                icon.place(x=x-4, y=y-4, width=88, height=108)
                # 改变背景颜色
                icon.config(bg="#333333" if self.settings["theme"] == "dark" else "#e0e0e0")
            
            def on_leave(event):
                # 恢复原始大小
                icon.config(font=("Segoe UI", 10))
                icon.place(x=x, y=y, width=80, height=100)
                # 恢复原始背景颜色
                icon.config(bg=bg_color)
            
            # 绑定事件
            icon.bind("<Enter>", on_hover)
            icon.bind("<Leave>", on_leave)
            
            return icon
        
        # 创建文件夹图标
        self.folder_icon = create_desktop_icon(self.folder_icon_photo, "文件夹", self.open_file_manager, 60, 60)
        
        # 加载文件管理器图标
        file_manager_icon_path = os.path.join(current_dir, "tb", "wjglq tb.png")
        try:
            self.file_manager_icon_image = Image.open(file_manager_icon_path)
            self.file_manager_icon_image = self.file_manager_icon_image.resize((64, 64), Image.Resampling.LANCZOS)
            self.file_manager_icon_photo = ImageTk.PhotoImage(self.file_manager_icon_image)
        except Exception as e:
            print(f"加载文件管理器图标失败: {e}")
            self.file_manager_icon_photo = self.folder_icon_photo
        
        # 创建文档图标
        self.doc_icon = create_desktop_icon(self.folder_icon_photo, "文档", lambda: self.show_message("文档", "文档功能开发中..."), 180, 60)
        
        # 创建设置图标
        self.settings_icon = create_desktop_icon(self.folder_icon_photo, "设置", self.open_settings, 60, 180)
        
        # 创建回收站图标
        self.trash_icon = create_desktop_icon(self.folder_icon_photo, "回收站", lambda: self.show_message("回收站", "回收站功能开发中..."), 180, 180)
    
    def boot_animation(self):
        # 开机动画（在最顶层）
        boot_frame = tk.Frame(self.root, bg="#1a1a1a")
        boot_frame.place(x=0, y=0, relwidth=1, relheight=1)
        boot_frame.lift()  # 确保在最顶层
        
        boot_label = tk.Label(boot_frame, text="Soso OS", font=("Arial", 48, "bold"), 
                              bg="#1a1a1a", fg="white")
        boot_label.place(relx=0.5, rely=0.4, anchor="center")
        
        loading = tk.Label(boot_frame, text="", font=("Arial", 24), bg="#1a1a1a", fg="white")
        loading.place(relx=0.5, rely=0.6, anchor="center")
        
        # 立即销毁启动画面（不显示动画）
        def destroy_boot_frame():
            try:
                if boot_frame.winfo_exists():
                    boot_frame.destroy()
                    print("启动画面已销毁")
            except Exception as e:
                print(f"销毁启动画面失败: {e}")
        
        # 立即销毁启动画面，不显示动画
        self.root.after(100, destroy_boot_frame)
    
    def create_window(self, title, width=800, height=600):
        try:
            self.window_counter += 1
            window_id = f"window_{self.window_counter}"
            
            # 窗口默认位置和大小
            x = (self.screen_width - width) // 2
            y = (self.screen_height - height) // 2 - 40
            
            # 创建阴影框架
            shadow_frame = tk.Frame(self.window_container, bg="#000000", relief="flat", bd=0)
            shadow_frame.place(x=x-5, y=y-5, width=width+10, height=height+10)
            
            # 创建窗口框架
            window_frame = tk.Frame(shadow_frame, bg="#1e1e1e", relief="flat", bd=0, highlightthickness=0)
            window_frame.pack(fill="both", expand=True, padx=2, pady=2)
            
            # 标题栏
            title_bar = tk.Frame(window_frame, bg="#1e1e1e", height=32)
            title_bar.pack(fill="x")
            title_bar.pack_propagate(False)
            
            title_label = tk.Label(title_bar, text=title, bg="#1e1e1e", fg="white", font=("Segoe UI", 10))
            title_label.pack(side="left", padx=12)
            
            # 窗口控制按钮
            btn_frame = tk.Frame(title_bar, bg="#1e1e1e")
            btn_frame.pack(side="right")
            
            minimize_btn = tk.Button(btn_frame, text="—", bg="#1e1e1e", fg="white", 
                                    relief="flat", width=4, height=1, font=("Segoe UI", 9), command=lambda: self.minimize_window(window_id))
            minimize_btn.pack(side="left", padx=1)
            
            maximize_btn = tk.Button(btn_frame, text="□", bg="#1e1e1e", fg="white", 
                                    relief="flat", width=4, height=1, font=("Segoe UI", 9), command=lambda: self.toggle_maximize(window_id))
            maximize_btn.pack(side="left", padx=1)
            
            close_btn = tk.Button(btn_frame, text="×", bg="#1e1e1e", fg="white", 
                                 relief="flat", width=4, height=1, font=("Segoe UI", 9), command=lambda: self.close_window(window_id))
            close_btn.pack(side="left", padx=1)
            
            # 添加悬停效果
            def on_hover(event):
                close_btn.config(bg="#e81123")
            
            def on_leave(event):
                close_btn.config(bg="#1e1e1e")
            
            close_btn.bind("<Enter>", on_hover)
            close_btn.bind("<Leave>", on_leave)
            
            # 内容区域
            if self.settings["theme"] == "dark":
                content_bg = "#1e1e1e"
            else:
                content_bg = "#f8f9fa"
            content_frame = tk.Frame(window_frame, bg=content_bg)
            content_frame.pack(fill="both", expand=True)
            
            # 调整大小的手柄（右下角）
            resize_handle = tk.Frame(window_frame, bg="#1e1e1e", width=15, height=15, cursor="size_nw_se")
            resize_handle.place(relx=1.0, rely=1.0, anchor="se")
            resize_handle.bind("<Button-1>", lambda e, wid=window_id: self.start_resize(e, wid))
            resize_handle.bind("<B1-Motion>", lambda e, wid=window_id: self.do_resize(e, wid))
            
            # 存储窗口信息
            self.windows[window_id] = {
                'frame': window_frame,
                'shadow_frame': shadow_frame,
                'content': content_frame,
                'title': title,
                'minimized': False,
                'maximized': False,
                'taskbar_btn': None,
                'width': width,
                'height': height,
                'x': x,
                'y': y,
                'original_width': width,
                'original_height': height,
                'original_x': x,
                'original_y': y
            }
            
            # 窗口打开动画（从小到大）
            self.animate_window_open(window_id, x, y, width, height)
            
            # 设置拖动功能
            self.make_draggable(window_frame, title_bar, window_id)
            
            # 添加到任务栏
            self.add_to_taskbar(window_id, title)
            self.set_active_window(window_id)
            
            return window_id, content_frame
        except Exception as e:
            print(f"创建窗口失败: {e}")
            self.show_message("错误", f"创建窗口失败: {e}")
            return None, None
    
    def animate_window_open(self, window_id, x, y, target_width, target_height):
        """窗口打开动画：从小到大"""
        if window_id not in self.windows:
            return
        
        window_info = self.windows[window_id]
        window_frame = window_info['frame']
        shadow_frame = window_info['shadow_frame']
        
        # 动画参数
        steps = 20
        current_step = 0
        
        def animate_step():
            nonlocal current_step
            if current_step <= steps and window_id in self.windows:
                # 计算当前大小（使用缓动函数，使动画更自然）
                progress = current_step / steps
                # 使用缓动函数，使动画开始慢，中间快，结束慢
                ease_progress = 1 - (1 - progress) ** 3
                current_width = int(target_width * ease_progress)
                current_height = int(target_height * ease_progress)
                
                # 确保最小尺寸
                current_width = max(current_width, 50)
                current_height = max(current_height, 30)
                
                # 居中显示
                current_x = x + (target_width - current_width) // 2
                current_y = y + (target_height - current_height) // 2
                
                # 更新阴影框架
                shadow_frame.place(x=current_x-5, y=current_y-5, width=current_width+10, height=current_height+10)
                
                current_step += 1
                if current_step <= steps:
                    self.root.after(10, animate_step)
                else:
                    # 动画完成，设置最终位置
                    shadow_frame.place(x=x-5, y=y-5, width=target_width+10, height=target_height+10)
                    window_info['x'] = x
                    window_info['y'] = y
                    window_info['width'] = target_width
                    window_info['height'] = target_height
        
        animate_step()
    
    def animate_window_close(self, window_id):
        """窗口关闭动画：从大到小"""
        if window_id not in self.windows:
            return
        
        window_info = self.windows[window_id]
        window_frame = window_info['frame']
        shadow_frame = window_info['shadow_frame']
        
        # 保存当前尺寸
        current_width = window_info['width']
        current_height = window_info['height']
        current_x = window_info['x']
        current_y = window_info['y']
        
        # 动画参数
        steps = 15
        current_step = 0
        
        def animate_step():
            nonlocal current_step
            if current_step <= steps and window_id in self.windows:
                # 计算当前大小
                progress = current_step / steps
                # 使用缓动函数，使动画更自然
                ease_progress = progress ** 2
                current_width_new = int(current_width * (1 - ease_progress))
                current_height_new = int(current_height * (1 - ease_progress))
                
                # 确保最小尺寸
                current_width_new = max(current_width_new, 10)
                current_height_new = max(current_height_new, 10)
                
                # 居中显示
                current_x_new = current_x + (current_width - current_width_new) // 2
                current_y_new = current_y + (current_height - current_height_new) // 2
                
                # 更新阴影框架
                shadow_frame.place(x=current_x_new-5, y=current_y_new-5, width=current_width_new+10, height=current_height_new+10)
                
                current_step += 1
                if current_step <= steps:
                    self.root.after(10, animate_step)
                else:
                    # 动画完成，关闭窗口
                    self.close_window(window_id, animate=False)
        
        animate_step()
    
    def toggle_maximize(self, window_id):
        """切换窗口最大化/还原"""
        try:
            if window_id not in self.windows:
                return
            
            window_info = self.windows[window_id]
            window_frame = window_info['frame']
            shadow_frame = window_info['shadow_frame']
            
            if not window_frame.winfo_exists():
                return
            
            if window_info['maximized']:
                # 还原窗口
                try:
                    shadow_frame.place(
                        x=window_info['original_x']-5,
                        y=window_info['original_y']-5,
                        width=window_info['original_width']+10,
                        height=window_info['original_height']+10
                    )
                    window_info['x'] = window_info['original_x']
                    window_info['y'] = window_info['original_y']
                    window_info['width'] = window_info['original_width']
                    window_info['height'] = window_info['original_height']
                    window_info['maximized'] = False
                except Exception as e:
                    print(f"还原窗口失败: {e}")
            else:
                # 保存当前位置和大小
                window_info['original_x'] = window_info['x']
                window_info['original_y'] = window_info['y']
                window_info['original_width'] = window_info['width']
                window_info['original_height'] = window_info['height']
                
                # 最大化窗口（填满桌面区域，留出任务栏空间）
                taskbar_height = 40
                try:
                    shadow_frame.place(x=-5, y=-5, width=self.screen_width+10, 
                                     height=self.screen_height - taskbar_height + 10)
                    window_info['x'] = 0
                    window_info['y'] = 0
                    window_info['width'] = self.screen_width
                    window_info['height'] = self.screen_height - taskbar_height
                    window_info['maximized'] = True
                except Exception as e:
                    print(f"最大化窗口失败: {e}")
        except Exception as e:
            print(f"切换窗口最大化状态失败: {e}")
    
    def start_resize(self, event, window_id):
        """开始调整窗口大小"""
        if window_id in self.windows:
            window_info = self.windows[window_id]
            window_info['resize_start_x'] = event.x_root
            window_info['resize_start_y'] = event.y_root
            window_info['resize_start_width'] = window_info['width']
            window_info['resize_start_height'] = window_info['height']
    
    def do_resize(self, event, window_id):
        """执行窗口大小调整"""
        if window_id not in self.windows:
            return
        
        window_info = self.windows[window_id]
        window_frame = window_info['frame']
        shadow_frame = window_info['shadow_frame']
        
        # 计算新的尺寸
        delta_x = event.x_root - window_info['resize_start_x']
        delta_y = event.y_root - window_info['resize_start_y']
        
        new_width = max(200, window_info['resize_start_width'] + delta_x)
        new_height = max(150, window_info['resize_start_height'] + delta_y)
        
        # 应用新尺寸
        shadow_frame.place(width=new_width+10, height=new_height+10)
        window_info['width'] = new_width
        window_info['height'] = new_height
    
    def make_draggable(self, window_frame, title_bar, window_id):
        """使窗口可拖动"""
        # 存储拖动起始位置
        drag_data = {'start_x': 0, 'start_y': 0, 'window_x': 0, 'window_y': 0, 'dragging': False}
        
        def on_drag_start(event):
            try:
                # 标记开始拖动
                drag_data['dragging'] = True
                # 记录鼠标按下时的位置
                drag_data['start_x'] = event.x_root
                drag_data['start_y'] = event.y_root
                # 记录窗口当前位置
                drag_data['window_x'] = window_frame.winfo_x()
                drag_data['window_y'] = window_frame.winfo_y()
                
                self.set_active_window_by_frame(window_frame)
                
                # 如果窗口已最大化，点击标题栏时还原
                if window_id in self.windows and self.windows[window_id]['maximized']:
                    self.toggle_maximize(window_id)
                    # 重新获取窗口位置
                    drag_data['window_x'] = window_frame.winfo_x()
                    drag_data['window_y'] = window_frame.winfo_y()
            except Exception as e:
                print(f"开始拖动失败: {e}")
                drag_data['dragging'] = False
        
        def on_drag_motion(event):
            try:
                if not drag_data['dragging']:
                    return
                
                if window_id not in self.windows or self.windows[window_id]['maximized']:
                    return
                
                # 计算新位置
                delta_x = event.x_root - drag_data['start_x']
                delta_y = event.y_root - drag_data['start_y']
                
                new_x = drag_data['window_x'] + delta_x
                new_y = drag_data['window_y'] + delta_y
                
                # 确保窗口不会被拖出屏幕
                window_width = window_frame.winfo_width()
                window_height = window_frame.winfo_height()
                new_x = max(0, min(new_x, self.screen_width - window_width))
                new_y = max(0, min(new_y, self.screen_height - window_height - 40))  # 留出任务栏空间
                
                # 先更新窗口信息
                self.windows[window_id]['x'] = new_x
                self.windows[window_id]['y'] = new_y
                
                # 应用新位置（使用place方法，与动画保持一致）
                shadow_frame.place(x=new_x-5, y=new_y-5, width=window_width+10, height=window_height+10)
            except Exception as e:
                print(f"拖动窗口失败: {e}")
        
        def on_drag_end(event):
            # 标记拖动结束
            drag_data['dragging'] = False
        
        # 绑定事件
        title_bar.bind("<Button-1>", on_drag_start)
        title_bar.bind("<B1-Motion>", on_drag_motion)
        title_bar.bind("<ButtonRelease-1>", on_drag_end)
    
    def set_active_window_by_frame(self, frame):
        for window_id, window_info in self.windows.items():
            if window_info['frame'] == frame:
                self.set_active_window(window_id)
                break
    
    def set_active_window(self, window_id):
        if self.active_window and self.active_window in self.windows:
            old_window = self.windows[self.active_window]['frame']
            old_window.config(bg="#3d3d3d")
            if self.windows[self.active_window]['taskbar_btn']:
                self.windows[self.active_window]['taskbar_btn'].config(bg="#1e1e1e")
        
        self.active_window = window_id
        if window_id in self.windows:
            window_info = self.windows[window_id]
            window_info['frame'].config(bg="#4d4d4d")
            window_info['frame'].lift()
            if window_info['taskbar_btn']:
                window_info['taskbar_btn'].config(bg="#3a3a3a")
    
    def add_to_taskbar(self, window_id, title):
        btn = tk.Button(self.taskbar_center_inner, text=title[:15], bg="#1e1e1e", fg="white",
                       relief="flat", padx=10, font=("Segoe UI", 10), command=lambda: self.restore_window(window_id))
        btn.pack(side="left", padx=2)
        
        # 添加悬停效果
        def on_hover(event):
            btn.config(bg="#333333")
        
        def on_leave(event):
            if window_id == self.active_window:
                btn.config(bg="#3a3a3a")
            else:
                btn.config(bg="#1e1e1e")
        
        btn.bind("<Enter>", on_hover)
        btn.bind("<Leave>", on_leave)
        
        self.windows[window_id]['taskbar_btn'] = btn
    
    def minimize_window(self, window_id):
        if window_id in self.windows:
            self.windows[window_id]['frame'].place_forget()
            self.windows[window_id]['minimized'] = True
    
    def restore_window(self, window_id):
        if window_id in self.windows:
            window_info = self.windows[window_id]
            if window_info['minimized']:
                window_info['frame'].place(
                    x=window_info['x'],
                    y=window_info['y'],
                    width=window_info['width'],
                    height=window_info['height']
                )
                window_info['minimized'] = False
            self.set_active_window(window_id)
    
    def close_window(self, window_id, animate=True):
        try:
            if window_id in self.windows:
                if animate:
                    # 使用关闭动画
                    self.animate_window_close(window_id)
                else:
                    # 直接关闭窗口
                    window_info = self.windows[window_id]
                    # 清理窗口资源
                    if window_info['shadow_frame'].winfo_exists():
                        window_info['shadow_frame'].destroy()
                    if window_info['taskbar_btn'] and window_info['taskbar_btn'].winfo_exists():
                        window_info['taskbar_btn'].destroy()
                    # 清理其他可能的资源引用
                    for key in list(window_info.keys()):
                        if key not in ['frame', 'shadow_frame', 'taskbar_btn']:
                            window_info[key] = None
                    del self.windows[window_id]
                    if self.active_window == window_id:
                        self.active_window = None
        except Exception as e:
            print(f"关闭窗口失败: {e}")
    
    def toggle_start_menu(self):
        try:
            # 检查开始菜单是否存在
            if hasattr(self, 'start_menu'):
                # 检查开始菜单是否显示
                if self.start_menu.winfo_exists() and self.start_menu.winfo_ismapped():
                    # 关闭动画
                    self.animate_start_menu_close()
                else:
                    # 重新创建开始菜单（如果不存在）
                    if not hasattr(self, 'start_menu') or not self.start_menu.winfo_exists():
                        # 调整开始菜单高度，使其不会超出屏幕
                        menu_height = 500  # 合适的高度，不会超出屏幕
                        self.start_menu = tk.Frame(self.root, width=600, height=menu_height, bg="#1f1f1f", relief="flat", bd=0, highlightthickness=0)
                    # 定位开始菜单，Windows 11风格居中显示
                    # 任务栏高度
                    taskbar_height = 40
                    # 开始菜单的位置：屏幕中央下方，任务栏上方
                    x = self.screen_width // 2
                    y = self.screen_height - taskbar_height - 1
                    self.start_menu.place(x=x, y=y, anchor="s")
                    self.start_menu.lift()  # 确保在最顶层
                    self.populate_start_menu()
                    # 打开动画
                    self.animate_start_menu_open()
        except Exception as e:
            print(f"切换开始菜单失败: {e}")
    
    def animate_start_menu_open(self):
        """开始菜单打开动画"""
        if not hasattr(self, 'start_menu') or not self.start_menu.winfo_exists():
            return
        
        # 任务栏高度
        taskbar_height = 48
        # 开始菜单底部的y坐标：屏幕高度 - 任务栏高度 - 1（与任务栏顶部对齐）
        start_menu_bottom_y = self.screen_height - taskbar_height - 1
        
        # 初始状态：从任务栏顶部的位置开始，保持实际高度但隐藏内容
        self.start_menu.place_configure(height=500, y=start_menu_bottom_y)
        
        # 动画参数
        target_y = start_menu_bottom_y - 500  # 开始菜单高度
        steps = 20
        current_step = 0
        
        def animate_step():
            nonlocal current_step
            if current_step <= steps:
                # 计算当前位置
                progress = current_step / steps
                # 使用缓动函数
                ease_progress = 1 - (1 - progress) ** 3
                current_y = start_menu_bottom_y - int(500 * ease_progress)
                
                # 更新位置
                self.start_menu.place_configure(y=current_y)
                
                current_step += 1
                if current_step <= steps:
                    self.root.after(8, animate_step)
        
        animate_step()
    
    def animate_start_menu_close(self):
        """开始菜单关闭动画"""
        if not hasattr(self, 'start_menu') or not self.start_menu.winfo_exists():
            return
        
        # 任务栏高度
        taskbar_height = 48
        # 开始菜单底部的y坐标：屏幕高度 - 任务栏高度 - 1（与任务栏顶部对齐）
        start_menu_bottom_y = self.screen_height - taskbar_height - 1
        
        # 初始状态
        current_y = start_menu_bottom_y - 500  # 开始菜单的当前y坐标
        
        # 动画参数
        steps = 15
        current_step = 0
        
        def animate_step():
            nonlocal current_step, current_y
            if current_step <= steps:
                # 计算当前位置
                progress = current_step / steps
                # 使用缓动函数
                ease_progress = progress ** 2
                current_y_new = current_y + int(500 * ease_progress)
                
                # 更新位置
                self.start_menu.place_configure(y=current_y_new)
                
                current_step += 1
                if current_step <= steps:
                    self.root.after(8, animate_step)
                else:
                    # 动画完成，隐藏菜单
                    self.start_menu.place_forget()
        
        animate_step()
    
    def populate_start_menu(self):
        # 清除所有子组件
        for widget in self.start_menu.winfo_children():
            widget.destroy()
        
        # 创建主框架，分为左右两部分
        main_frame = tk.Frame(self.start_menu, bg="#1f1f1f")
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 左侧：应用列表
        left_frame = tk.Frame(main_frame, bg="#1f1f1f")
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # 右侧：快捷设置和用户信息
        right_frame = tk.Frame(main_frame, bg="#2a2a2a", width=200)
        right_frame.pack(side="right", fill="y", padx=(10, 0))
        right_frame.pack_propagate(False)
        
        # 左侧内容
        # 常用应用标题
        frequent_label = tk.Label(left_frame, text="固定应用", font=('Segoe UI', 12, "bold"), 
                                bg="#1f1f1f", fg="white")
        frequent_label.pack(anchor="w", pady=(5, 5))
        
        # 创建滚动区域
        scroll_frame = tk.Frame(left_frame, bg="#1f1f1f")
        scroll_frame.pack(fill="both", expand=True, pady=5)
        
        # 创建滚动条，设置与背景匹配的颜色
        scrollbar = tk.Scrollbar(scroll_frame, orient="vertical", bg="#1f1f1f", troughcolor="#1f1f1f", activebackground="#333333", highlightthickness=0)
        scrollbar.pack(side="right", fill="y")
        
        # 创建Canvas作为滚动区域，消除边框
        canvas = tk.Canvas(scroll_frame, bg="#1f1f1f", yscrollcommand=scrollbar.set, highlightthickness=0, bd=0)
        canvas.pack(side="left", fill="both", expand=True)
        
        # 关联滚动条和Canvas
        scrollbar.config(command=canvas.yview)
        
        # 创建内部框架用于放置应用按钮
        inner_frame = tk.Frame(canvas, bg="#1f1f1f")
        canvas.create_window((0, 0), window=inner_frame, anchor="nw")
        
        # 基础应用
        base_apps = ["文件管理器", "文本编辑器", "浏览器", "图片打开器", "任务管理器", "应用商店", "Soso Game", "Soso AI", "设置"]
        for app in base_apps:
            app_button = tk.Button(inner_frame, text=app, width=30, bg="#1f1f1f", fg="white",
                                  relief="flat", font=('Segoe UI', 11), command=lambda a=app: self.launch_app(a))
            app_button.pack(anchor="w", pady=3)
            
            # 添加悬停效果
            def on_hover(event, btn=app_button):
                btn.config(bg="#333333")
            
            def on_leave(event, btn=app_button):
                btn.config(bg="#1f1f1f")
            
            app_button.bind("<Enter>", on_hover)
            app_button.bind("<Leave>", on_leave)
        
        # 已安装的应用商店应用
        installed_apps = load_apps()
        installed_apps = [app for app in installed_apps if app['status'] == "installed"]
        
        if installed_apps:
            # 应用标题
            apps_label = tk.Label(inner_frame, text="已安装应用", font=('Segoe UI', 10, "bold"), 
                                bg="#1f1f1f", fg="white")
            apps_label.pack(anchor="w", pady=(15, 5))
            
            for app in installed_apps:
                app_button = tk.Button(inner_frame, text=app['name'], width=30, bg="#1f1f1f", fg="white",
                                      relief="flat", font=('Segoe UI', 11), command=lambda a=app['name']: self.launch_app(a))
                app_button.pack(anchor="w", pady=3)
                
                # 添加悬停效果
                def on_hover(event, btn=app_button):
                    btn.config(bg="#333333")
                
                def on_leave(event, btn=app_button):
                    btn.config(bg="#1f1f1f")
                
                app_button.bind("<Enter>", on_hover)
                app_button.bind("<Leave>", on_leave)
        
        # 右侧内容
        # 用户信息区域
        user_frame = tk.Frame(right_frame, bg="#2a2a2a")
        user_frame.pack(fill="x", pady=10, padx=10)
        
        # 用户名
        username = self.current_user['fullname'] if self.current_user else "用户"
        user_name_label = tk.Label(user_frame, text=username, font=('Segoe UI', 11, "bold"), bg="#2a2a2a", fg="white")
        user_name_label.pack(anchor="w")
        
        # 快捷设置标题
        settings_label = tk.Label(right_frame, text="快捷设置", font=('Segoe UI', 10, "bold"), 
                                bg="#2a2a2a", fg="white")
        settings_label.pack(anchor="w", pady=(15, 5), padx=10)
        
        # 快捷设置按钮
        quick_settings = ["设置", "电源选项", "网络", "音量"]
        for setting in quick_settings:
            if setting == "设置":
                command = self.open_settings
            else:
                command = lambda s=setting: self.show_message(s, f"{s}功能开发中...")
            setting_button = tk.Button(right_frame, text=setting, width=15, bg="#2a2a2a", fg="white",
                                      relief="flat", font=('Segoe UI', 10), command=command)
            setting_button.pack(anchor="w", pady=3, padx=10)
            
            # 添加悬停效果
            def on_hover(event, btn=setting_button):
                btn.config(bg="#3a3a3a")
            
            def on_leave(event, btn=setting_button):
                btn.config(bg="#2a2a2a")
            
            setting_button.bind("<Enter>", on_hover)
            setting_button.bind("<Leave>", on_leave)
        
        # 底部系统操作
        system_frame = tk.Frame(right_frame, bg="#2a2a2a")
        system_frame.pack(fill="x", pady=(20, 0), padx=10)
        
        # 关机按钮
        shutdown_button = tk.Button(system_frame, text="关机", width=15, bg="#2a2a2a", fg="white",
                                  relief="flat", font=('Segoe UI', 11), command=self.shutdown)
        shutdown_button.pack(anchor="w")
        
        # 添加悬停效果
        def on_hover(event, btn=shutdown_button):
            btn.config(bg="#e81123")
        
        def on_leave(event, btn=shutdown_button):
            btn.config(bg="#2a2a2a")
        
        shutdown_button.bind("<Enter>", on_hover)
        shutdown_button.bind("<Leave>", on_leave)
        
        # 配置滚动区域
        def configure_scroll_region(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        inner_frame.bind("<Configure>", configure_scroll_region)
    
    def launch_app(self, app):
        if app == "文件管理器":
            self.open_file_manager()
        elif app == "文本编辑器":
            self.open_text_editor()
        elif app == "浏览器":
            self.open_browser()
        elif app == "图片打开器":
            self.open_image_viewer()
        elif app == "任务管理器":
            self.open_task_manager()
        elif app == "应用商店":
            self.open_app_store()
        elif app == "设置":
            self.open_settings()
        elif app == "Soso Game":
            self.open_soso_game()
        elif app == "Soso AI":
            self.open_soso_ai()
        elif app == "关机":
            self.shutdown()
        # 应用商店安装的应用
        elif app == "计算器":
            self.open_calculator()
        elif app == "画图":
            self.open_paint()
        elif app == "音乐播放器":
            self.open_music_player()
        elif app == "视频播放器":
            self.open_video_player()
        elif app == "天气":
            self.open_weather()
        
        # 使用关闭动画关闭开始菜单
        self.animate_start_menu_close()
    
    def launch_app_by_id(self, app_id):
        """根据应用ID启动应用"""
        app_map = {
            "calculator": self.open_calculator,
            "paint": self.open_paint,
            "music": self.open_music_player,
            "video": self.open_video_player,
            "weather": self.open_weather
        }
        
        if app_id in app_map:
            app_map[app_id]()
        else:
            self.show_message("错误", "应用未找到或未安装")
    
    def show_message(self, title, message):
        window_id, content = self.create_window(title, 400, 200)
        # 根据主题设置颜色
        if self.settings["theme"] == "dark":
            bg_color = "#1e1e1e"
            fg_color = "white"
        else:
            bg_color = "#f0f0f0"
            fg_color = "black"
        label = tk.Label(content, text=message, bg=bg_color, fg=fg_color, font=("Arial", 12))
        label.pack(expand=True)
        
        ok_btn = tk.Button(content, text="确定", command=lambda: self.close_window(window_id), bg=bg_color, fg=fg_color)
        ok_btn.pack(pady=10)
    
    def blue_screen_of_death(self):
        """显示蓝屏崩溃界面"""
        # 创建全屏窗口
        window_id, content = self.create_window("错误", self.screen_width, self.screen_height)
        
        # 设置蓝屏背景
        content.config(bg="#0078d7")
        
        # 错误信息
        error_frame = tk.Frame(content, bg="#0078d7")
        error_frame.pack(expand=True)
        
        # 错误图标
        error_label = tk.Label(error_frame, text="⚠️", font=("Arial", 48), bg="#0078d7", fg="white")
        error_label.pack(pady=20)
        
        # 错误信息
        error_text = "啊哦！你的电脑出现了一点小问题，需要重启。"
        error_message = tk.Label(error_frame, text=error_text, font=("Arial", 16), bg="#0078d7", fg="white")
        error_message.pack(pady=10)
        
        # 倒计时显示
        countdown_var = tk.StringVar(value="我们将在10s后重启...")
        countdown_label = tk.Label(error_frame, textvariable=countdown_var, font=("Arial", 14), bg="#0078d7", fg="white")
        countdown_label.pack(pady=20)
        
        # 倒计时函数
        def countdown(seconds):
            if seconds >= 0:
                countdown_var.set(f"我们将在{seconds}s后重启...")
                # 1秒后调用自身
                countdown_label.after(1000, lambda: countdown(seconds - 1))
            else:
                # 倒计时结束，关闭窗口
                self.close_window(window_id)
        
        # 开始倒计时
        countdown(10)
    
    def open_file_manager(self):
        window_id, content = self.create_window("文件管理器", 800, 600)
        
        # 根据主题设置颜色
        if self.settings["theme"] == "dark":
            bg_color = "#1e1e1e"
            fg_color = "white"
            entry_bg = "#2d2d2d"
            entry_fg = "white"
            button_bg = "#2d2d2d"
            button_fg = "white"
        else:
            bg_color = "#f0f0f0"
            fg_color = "black"
            entry_bg = "white"
            entry_fg = "black"
            button_bg = "#e0e0e0"
            button_fg = "black"
        
        # 路径显示和搜索栏
        path_frame = tk.Frame(content, bg=bg_color)
        path_frame.pack(fill="x", padx=10, pady=5)
        
        self.path_var = tk.StringVar()
        self.path_var.set(self.desktop_path)
        path_entry = tk.Entry(path_frame, textvariable=self.path_var, font=("Segoe UI", 10), bg=entry_bg, fg=entry_fg, insertbackground=entry_fg)
        path_entry.pack(side="left", fill="x", expand=True, padx=5)
        
        # 搜索功能
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(path_frame, textvariable=self.search_var, font=('Segoe UI', 10), bg=entry_bg, fg=entry_fg, insertbackground=entry_fg, width=20)
        search_entry.pack(side="left", padx=5)
        
        search_button = tk.Button(path_frame, text="搜索", command=self.search_files, bg=button_bg, fg=button_fg, relief="flat", font=("Segoe UI", 10))
        search_button.pack(side="left", padx=5)
        
        # 导航按钮
        nav_frame = tk.Frame(content, bg=bg_color)
        nav_frame.pack(fill="x", padx=10, pady=5)
        
        tk.Button(nav_frame, text="上一级", command=self.navigate_up, bg=button_bg, fg=button_fg, relief="flat", font=("Segoe UI", 10)).pack(side="left", padx=5)
        tk.Button(nav_frame, text="刷新", command=self.refresh_files, bg=button_bg, fg=button_fg, relief="flat", font=("Segoe UI", 10)).pack(side="left", padx=5)
        tk.Button(nav_frame, text="新建文件夹", command=self.create_new_folder, bg=button_bg, fg=button_fg, relief="flat", font=("Segoe UI", 10)).pack(side="left", padx=5)
        tk.Button(nav_frame, text="新建文件", command=self.create_new_file, bg=button_bg, fg=button_fg, relief="flat", font=("Segoe UI", 10)).pack(side="left", padx=5)
        
        # 文件列表
        file_list_frame = tk.Frame(content, bg=bg_color)
        file_list_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # 列表框设置为支持图标
        self.file_list = tk.Listbox(file_list_frame, font=("Segoe UI", 11), bg="#000000", fg="#ffffff", selectbackground="#333333", selectforeground="#ffffff")
        # 确保列表框能够正确显示内容
        self.file_list.insert(tk.END, "正在加载...")
        # 确保列表框正确打包
        self.file_list.pack(fill="both", expand=True, side="left", padx=5, pady=5)
        # 强制更新列表框
        self.file_list.update_idletasks()
        
        file_scrollbar = tk.Scrollbar(file_list_frame, orient="vertical", command=self.file_list.yview, bg=bg_color, troughcolor=bg_color, activebackground="#333333" if self.settings["theme"] == "dark" else "#e0e0e0")
        file_scrollbar.pack(side="right", fill="y")
        self.file_list.config(yscrollcommand=file_scrollbar.set)
        
        # 右键菜单
        self.file_context_menu = tk.Menu(self.file_list, tearoff=0, bg="#1f1f1f", fg="white", font=('Segoe UI', 10))
        self.file_context_menu.add_command(label="打开", command=self.open_selected, background="#1f1f1f", foreground="white", font=('Segoe UI', 10))
        self.file_context_menu.add_command(label="复制", command=self.copy_selected, background="#1f1f1f", foreground="white", font=('Segoe UI', 10))
        self.file_context_menu.add_command(label="重命名", command=self.rename_selected, background="#1f1f1f", foreground="white", font=('Segoe UI', 10))
        self.file_context_menu.add_command(label="删除", command=self.delete_selected, background="#1f1f1f", foreground="white", font=('Segoe UI', 10))
        self.file_list.bind("<Button-3>", self.show_file_menu)
        self.file_list.bind("<Double-1>", self.open_selected)
        
        # 存储当前文件管理器信息
        self.current_file_manager = window_id
        self.refresh_files()
        
        # 绑定搜索框回车事件
        search_entry.bind('<Return>', lambda e: self.search_files())
        
        # 绑定路径输入框回车事件
        path_entry.bind('<Return>', lambda e: self.refresh_files())
    
    def navigate_up(self):
        current_path = self.path_var.get()
        parent_path = os.path.dirname(current_path)
        if parent_path != current_path:
            self.path_var.set(parent_path)
            self.refresh_files()
    
    def get_file_icon(self, file_path):
        """根据文件类型返回对应的图标描述"""
        if os.path.isdir(file_path):
            return "📁"
        else:
            ext = os.path.splitext(file_path)[1].lower()
            if ext in [".txt", ".md", ".rtf"]:
                return "📄"
            elif ext in [".jpg", ".jpeg", ".png", ".gif", ".bmp"]:
                return "🖼️"
            elif ext in [".pdf"]:
                return "� pdf"
            elif ext in [".doc", ".docx"]:
                return "📃"
            elif ext in [".xls", ".xlsx"]:
                return "📊"
            elif ext in [".py", ".java", ".c", ".cpp", ".js", ".html", ".css"]:
                return "💻"
            elif ext in [".exe", ".bat", ".sh"]:
                return "⚙️"
            elif ext in [".zip", ".rar", ".7z"]:
                return "📦"
            else:
                return "📄"
    
    def refresh_files(self, items=None):
        try:
            # 检查必要的变量是否存在
            if not hasattr(self, 'path_var') or not hasattr(self, 'file_list'):
                return
            
            current_path = self.path_var.get()
            self.file_list.delete(0, tk.END)
            
            # 先显示路径信息
            self.file_list.insert(tk.END, f"当前路径: {current_path}")
            self.file_list.insert(tk.END, "")
            
            # 测试列表框是否能够显示内容
            self.file_list.insert(tk.END, "测试: 列表框能够显示内容")
            self.file_list.insert(tk.END, "")
            
            if items is None:
                # 确保目录存在
                if not os.path.exists(current_path):
                    self.file_list.insert(tk.END, "目录不存在，正在创建...")
                    os.makedirs(current_path, exist_ok=True)
                    self.file_list.insert(tk.END, "目录创建成功")
                else:
                    self.file_list.insert(tk.END, "目录存在")
                
                # 尝试读取目录内容
                try:
                    items = os.listdir(current_path)
                    self.file_list.insert(tk.END, f"找到 {len(items)} 个项目")
                except Exception as e:
                    self.file_list.insert(tk.END, f"读取目录失败: {str(e)}")
                    items = []
                
                # 按类型排序：文件夹在前，文件在后
                items.sort(key=lambda x: (not os.path.isdir(os.path.join(current_path, x)), x.lower()))
            
            if not items:
                # 如果目录为空，显示提示
                self.file_list.insert(tk.END, "")
                self.file_list.insert(tk.END, "此文件夹为空")
            else:
                # 显示文件列表
                self.file_list.insert(tk.END, "")
                self.file_list.insert(tk.END, "文件列表:")
                for item in items:
                    item_path = os.path.join(current_path, item)
                    icon = self.get_file_icon(item_path)
                    if os.path.isdir(item_path):
                        self.file_list.insert(tk.END, f"{icon} [文件夹] {item}")
                    else:
                        self.file_list.insert(tk.END, f"{icon} [文件] {item}")
        except Exception as e:
            # 如果发生错误，创建一个新的列表框并显示错误信息
            if hasattr(self, 'file_list'):
                self.file_list.delete(0, tk.END)
                self.file_list.insert(tk.END, f"错误: {str(e)}")
            self.show_message("错误", f"无法读取目录: {e}")
        
        # 强制更新列表框
        if hasattr(self, 'file_list'):
            self.file_list.update_idletasks()
    
    def search_files(self):
        """搜索文件功能"""
        # 检查必要的变量是否存在
        if not hasattr(self, 'path_var') or not hasattr(self, 'search_var'):
            return
        
        current_path = self.path_var.get()
        search_term = self.search_var.get().lower()
        
        if not search_term:
            self.refresh_files()
            return
        
        try:
            items = os.listdir(current_path)
            # 过滤出包含搜索词的项目
            filtered_items = [item for item in items if search_term in item.lower()]
            # 按类型排序
            filtered_items.sort(key=lambda x: (not os.path.isdir(os.path.join(current_path, x)), x.lower()))
            
            self.refresh_files(filtered_items)
        except Exception as e:
            self.show_message("错误", f"搜索失败: {e}")
    
    def show_file_menu(self, event):
        # 检查必要的变量是否存在
        if not hasattr(self, 'file_list') or not hasattr(self, 'file_context_menu'):
            return
        
        self.file_list.selection_clear(0, tk.END)
        index = self.file_list.nearest(event.y)
        self.file_list.selection_set(index)
        self.file_context_menu.post(event.x_root, event.y_root)
    
    def open_selected(self, event=None):
        # 检查必要的变量是否存在
        if not hasattr(self, 'file_list') or not hasattr(self, 'path_var'):
            return
        
        selected = self.file_list.curselection()
        if selected:
            item = self.file_list.get(selected[0])
            # 提取文件/文件夹名称（去掉图标和类型标记）
            parts = item.split(" ", 2)
            if len(parts) >= 3:
                item_name = parts[2]
            else:
                item_name = parts[-1]
            item_path = os.path.join(self.path_var.get(), item_name)
            
            if os.path.isdir(item_path):
                self.path_var.set(item_path)
                self.refresh_files()
            else:
                self.show_message("打开文件", f"打开文件: {item_name}")
    
    def rename_selected(self):
        # 检查必要的变量是否存在
        if not hasattr(self, 'file_list') or not hasattr(self, 'path_var'):
            return
        
        selected = self.file_list.curselection()
        if selected:
            item = self.file_list.get(selected[0])
            # 提取文件/文件夹名称（去掉图标和类型标记）
            parts = item.split(" ", 2)
            if len(parts) >= 3:
                item_name = parts[2]
            else:
                item_name = parts[-1]
            item_path = os.path.join(self.path_var.get(), item_name)
            
            new_name = simpledialog.askstring("重命名", f"请输入新名称:", initialvalue=item_name)
            if new_name:
                new_path = os.path.join(self.path_var.get(), new_name)
                try:
                    os.rename(item_path, new_path)
                    self.refresh_files()
                except Exception as e:
                    self.show_message("错误", f"重命名失败: {e}")
    
    def delete_selected(self):
        try:
            selected = self.file_list.curselection()
            if selected:
                item = self.file_list.get(selected[0])
                # 提取文件/文件夹名称（去掉图标和类型标记）
                parts = item.split(" ", 2)
                if len(parts) >= 3:
                    item_name = parts[2]
                else:
                    item_name = parts[-1]
                item_path = os.path.join(self.path_var.get(), item_name)
                
                if messagebox.askyesno("删除", f"确定要删除 {item_name} 吗?"):
                    try:
                        if os.path.isdir(item_path):
                            shutil.rmtree(item_path)
                        else:
                            os.remove(item_path)
                        self.refresh_files()
                    except Exception as e:
                        self.show_message("错误", f"删除失败: {e}")
        except Exception as e:
            print(f"删除操作失败: {e}")
            self.show_message("错误", f"操作失败: {e}")
    
    def create_new_folder(self):
        try:
            folder_name = simpledialog.askstring("新建文件夹", "请输入文件夹名称:")
            if folder_name:
                current_path = self.path_var.get() if hasattr(self, 'path_var') else self.desktop_path
                folder_path = os.path.join(current_path, folder_name)
                try:
                    os.makedirs(folder_path, exist_ok=True)
                    if hasattr(self, 'file_list'):
                        self.refresh_files()
                    self.show_message("成功", f"文件夹 {folder_name} 创建成功!")
                except Exception as e:
                    self.show_message("错误", f"创建文件夹失败: {e}")
        except Exception as e:
            print(f"新建文件夹操作失败: {e}")
            self.show_message("错误", f"操作失败: {e}")
    
    def create_new_file(self):
        try:
            file_name = simpledialog.askstring("新建文件", "请输入文件名(包括后缀):")
            if file_name:
                current_path = self.path_var.get() if hasattr(self, 'path_var') else self.desktop_path
                file_path = os.path.join(current_path, file_name)
                try:
                    with open(file_path, 'w') as f:
                        pass
                    if hasattr(self, 'file_list'):
                        self.refresh_files()
                    self.show_message("成功", f"文件 {file_name} 创建成功!")
                except Exception as e:
                    self.show_message("错误", f"创建文件失败: {e}")
        except Exception as e:
            print(f"新建文件操作失败: {e}")
            self.show_message("错误", f"操作失败: {e}")
    
    def copy_selected(self):
        try:
            selected = self.file_list.curselection()
            if selected:
                self.copied_items = []
                for index in selected:
                    item = self.file_list.get(index)
                    # 提取文件/文件夹名称（去掉图标和类型标记）
                    parts = item.split(" ", 2)
                    if len(parts) >= 3:
                        item_name = parts[2]
                    else:
                        item_name = parts[-1]
                    item_path = os.path.join(self.path_var.get(), item_name)
                    self.copied_items.append(item_path)
                self.show_message("成功", f"已复制 {len(self.copied_items)} 个项目")
        except Exception as e:
            print(f"复制操作失败: {e}")
            self.show_message("错误", f"复制失败: {e}")
    
    def copy(self):
        if hasattr(self, 'file_list'):
            self.copy_selected()
        else:
            self.show_message("复制", "请先在文件管理器中选择要复制的项目")
    
    def paste(self):
        try:
            if not self.copied_items:
                self.show_message("粘贴", "没有可粘贴的项目")
                return
            
            current_path = self.path_var.get() if hasattr(self, 'path_var') else self.desktop_path
            
            for item_path in self.copied_items:
                item_name = os.path.basename(item_path)
                dest_path = os.path.join(current_path, item_name)
                
                # 处理目标路径已存在的情况
                counter = 1
                while os.path.exists(dest_path):
                    name, ext = os.path.splitext(item_name)
                    dest_path = os.path.join(current_path, f"{name} ({counter}){ext}")
                    counter += 1
                
                try:
                    if os.path.isdir(item_path):
                        shutil.copytree(item_path, dest_path)
                    else:
                        shutil.copy2(item_path, dest_path)
                except Exception as e:
                    print(f"粘贴 {item_name} 失败: {e}")
                    self.show_message("错误", f"粘贴 {item_name} 失败: {e}")
            
            if hasattr(self, 'file_list'):
                self.refresh_files()
            self.show_message("成功", f"已粘贴 {len(self.copied_items)} 个项目")
        except Exception as e:
            print(f"粘贴操作失败: {e}")
            self.show_message("错误", f"粘贴失败: {e}")
    
    def refresh(self):
        if hasattr(self, 'file_list'):
            self.refresh_files()
    
    def about(self):
        self.show_message("关于", "Soso OS v2.0\n发布者：弘宇工作室")
        if not hasattr(self, 'about_click_count'):
            self.about_click_count = 0
        self.about_click_count += 1
        if self.about_click_count >= 7:
            self.about_click_count = 0
            self.settings["developer_mode"] = True
            save_settings(self.settings)
            self.show_message("开发者模式", "已开启开发者模式！\n请关闭设置再重新打开查看开发者选项。")
    
    def open_text_editor(self):
        window_id, content = self.create_window("文本编辑器", 800, 600)
        
        # 文本编辑区域
        text = tk.Text(content, font=("Consolas", 12), undo=True)
        text.pack(fill="both", expand=True, padx=5, pady=5)
        
        # 状态栏
        status_bar = tk.Frame(content, height=20, bg="#f0f0f0")
        status_bar.pack(side="bottom", fill="x")
        
        line_col_label = tk.Label(status_bar, text="行: 1, 列: 1", bg="#f0f0f0", font=("Arial", 10))
        line_col_label.pack(side="left", padx=10)
        
        # 绑定事件以更新行列信息
        def update_line_col(event):
            try:
                line, col = text.index(tk.INSERT).split(".")
                line_col_label.config(text=f"行: {line}, 列: {col}")
            except:
                pass
        
        text.bind("<KeyRelease>", update_line_col)
        text.bind("<ButtonRelease-1>", update_line_col)
        
        # 存储当前打开的文件路径
        text.file_path = None
        
        # 菜单栏
        menu_bar = tk.Menu(content)
        
        # 文件菜单
        file_menu = tk.Menu(menu_bar, tearoff=0)
        file_menu.add_command(label="新建", command=lambda: self.new_file(text))
        file_menu.add_command(label="打开", command=lambda: self.open_file(text))
        file_menu.add_command(label="导入", command=lambda: self.import_text(text))
        file_menu.add_command(label="保存", command=lambda: self.save_text(text))
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=lambda: self.close_window(window_id))
        menu_bar.add_cascade(label="文件", menu=file_menu)
        
        # 编辑菜单
        edit_menu = tk.Menu(menu_bar, tearoff=0)
        edit_menu.add_command(label="撤销", command=lambda: text.edit_undo())
        edit_menu.add_command(label="重做", command=lambda: text.edit_redo())
        edit_menu.add_separator()
        edit_menu.add_command(label="剪切", command=lambda: text.event_generate("<<Cut>>"))
        edit_menu.add_command(label="复制", command=lambda: text.event_generate("<<Copy>>"))
        edit_menu.add_command(label="粘贴", command=lambda: text.event_generate("<<Paste>>"))
        edit_menu.add_separator()
        edit_menu.add_command(label="全选", command=lambda: text.tag_add(tk.SEL, "1.0", tk.END))
        menu_bar.add_cascade(label="编辑", menu=edit_menu)
        
        # 视图菜单
        view_menu = tk.Menu(menu_bar, tearoff=0)
        view_menu.add_command(label="字体大小+", command=lambda: self.change_font_size(text, 2))
        view_menu.add_command(label="字体大小-", command=lambda: self.change_font_size(text, -2))
        menu_bar.add_cascade(label="视图", menu=view_menu)
        
        # 语言菜单（语法高亮）
        lang_menu = tk.Menu(menu_bar, tearoff=0)
        lang_menu.add_command(label="无高亮", command=lambda: self.set_syntax_highlight(text, "none"))
        lang_menu.add_command(label="Python", command=lambda: self.set_syntax_highlight(text, "python"))
        lang_menu.add_command(label="HTML", command=lambda: self.set_syntax_highlight(text, "html"))
        lang_menu.add_command(label="CSS", command=lambda: self.set_syntax_highlight(text, "css"))
        lang_menu.add_command(label="JavaScript", command=lambda: self.set_syntax_highlight(text, "javascript"))
        menu_bar.add_cascade(label="语言", menu=lang_menu)
        
        # 设置菜单栏
        content.config(menu=menu_bar)
    
    def new_file(self, text_widget):
        """新建文件"""
        if text_widget.get(1.0, tk.END).strip():
            if messagebox.askyesno("新建文件", "当前文件有内容，是否保存？"):
                self.save_text(text_widget)
        text_widget.delete(1.0, tk.END)
        text_widget.file_path = None
    
    def open_file(self, text_widget):
        """打开文件"""
        if text_widget.get(1.0, tk.END).strip():
            if messagebox.askyesno("打开文件", "当前文件有内容，是否保存？"):
                self.save_text(text_widget)
        
        file_path = filedialog.askopenfilename(filetypes=[("文本文件", "*.txt;*.py;*.html;*.css;*.js"), ("所有文件", "*.*")])
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                text_widget.delete(1.0, tk.END)
                text_widget.insert(1.0, content)
                text_widget.file_path = file_path
                # 根据文件扩展名自动设置语法高亮
                ext = os.path.splitext(file_path)[1].lower()
                if ext == ".py":
                    self.set_syntax_highlight(text_widget, "python")
                elif ext == ".html":
                    self.set_syntax_highlight(text_widget, "html")
                elif ext == ".css":
                    self.set_syntax_highlight(text_widget, "css")
                elif ext == ".js":
                    self.set_syntax_highlight(text_widget, "javascript")
                else:
                    self.set_syntax_highlight(text_widget, "none")
            except Exception as e:
                self.show_message("错误", f"打开文件失败: {e}")
    
    def import_text(self, text_widget):
        """导入文件内容到当前光标位置"""
        file_path = filedialog.askopenfilename(filetypes=[("文本文件", "*.txt;*.py;*.html;*.css;*.js"), ("所有文件", "*.*")])
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                text_widget.insert(tk.INSERT, content)
            except Exception as e:
                self.show_message("错误", f"导入文件失败: {e}")
    
    def save_text(self, text_widget):
        """保存文件"""
        content = text_widget.get(1.0, tk.END)
        if text_widget.file_path:
            file_path = text_widget.file_path
        else:
            file_path = filedialog.asksaveasfilename(defaultextension=".txt")
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                text_widget.file_path = file_path
                self.show_message("成功", "文件保存成功!")
            except Exception as e:
                self.show_message("错误", f"保存失败: {e}")
    
    def change_font_size(self, text_widget, delta):
        """更改字体大小"""
        current_font = text_widget.cget("font").split()
        if len(current_font) >= 2:
            try:
                size = int(current_font[1])
                new_size = max(8, min(24, size + delta))
                text_widget.config(font=(current_font[0], new_size))
            except:
                pass
    
    def set_syntax_highlight(self, text_widget, language):
        """设置语法高亮"""
        # 清除所有标签
        for tag in text_widget.tag_names():
            if tag != "sel":
                text_widget.tag_delete(tag)
        
        # 定义颜色
        colors = {
            "keyword": "#ff7700",
            "string": "#00aa00",
            "comment": "#888888",
            "number": "#0000ff",
            "function": "#0000ff",
            "tag": "#0000ff",
            "attribute": "#ff00ff"
        }
        
        # 创建标签
        for tag, color in colors.items():
            text_widget.tag_configure(tag, foreground=color)
        
        if language == "none":
            return
        
        # 获取文本内容
        content = text_widget.get(1.0, tk.END)
        
        # Python 语法高亮
        if language == "python":
            keywords = ["def", "class", "import", "from", "if", "elif", "else", "for", "while", "try", "except", "finally", "with", "as", "return", "break", "continue", "pass", "True", "False", "None"]
            
            # 高亮关键字
            for keyword in keywords:
                start = 1.0
                while True:
                    pos = text_widget.search(keyword, start, stopindex=tk.END, regexp=False)
                    if not pos:
                        break
                    end = f"{pos}+{len(keyword)}c"
                    # 确保是完整单词
                    if (pos == "1.0" or text_widget.get(f"{pos}-1c", pos) not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_") and \
                       (text_widget.get(end, f"{end}+1c") not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_"):
                        text_widget.tag_add("keyword", pos, end)
                    start = end
            
            # 高亮字符串
            start = 1.0
            while True:
                # 单引号字符串
                pos = text_widget.search("'", start, stopindex=tk.END)
                if not pos:
                    break
                end = text_widget.search("'", f"{pos}+1c", stopindex=tk.END)
                if end:
                    text_widget.tag_add("string", pos, f"{end}+1c")
                    start = f"{end}+1c"
                else:
                    start = f"{pos}+1c"
            
            # 双引号字符串
            start = 1.0
            while True:
                pos = text_widget.search('"', start, stopindex=tk.END)
                if not pos:
                    break
                end = text_widget.search('"', f"{pos}+1c", stopindex=tk.END)
                if end:
                    text_widget.tag_add("string", pos, f"{end}+1c")
                    start = f"{end}+1c"
                else:
                    start = f"{pos}+1c"
            
            # 高亮注释
            start = 1.0
            while True:
                pos = text_widget.search("#", start, stopindex=tk.END)
                if not pos:
                    break
                end = f"{pos} lineend"
                text_widget.tag_add("comment", pos, end)
                start = end
        
        # HTML 语法高亮
        elif language == "html":
            # 高亮标签
            start = 1.0
            while True:
                pos = text_widget.search("<", start, stopindex=tk.END)
                if not pos:
                    break
                end = text_widget.search(">", f"{pos}+1c", stopindex=tk.END)
                if end:
                    # 高亮标签名
                    tag_start = f"{pos}+1c"
                    tag_end = text_widget.search(" ", tag_start, stopindex=end)
                    if not tag_end:
                        tag_end = end
                    text_widget.tag_add("tag", tag_start, tag_end)
                    # 高亮属性
                    attr_start = tag_end
                    while attr_start < end:
                        attr_name_end = text_widget.search("=", attr_start, stopindex=end)
                        if not attr_name_end:
                            break
                        text_widget.tag_add("attribute", attr_start, attr_name_end)
                        # 高亮属性值
                        val_start = text_widget.search("'|\"", f"{attr_name_end}+1c", stopindex=end)
                        if val_start:
                            val_end = text_widget.search(text_widget.get(val_start, f"{val_start}+1c"), f"{val_start}+1c", stopindex=end)
                            if val_end:
                                text_widget.tag_add("string", val_start, f"{val_end}+1c")
                                attr_start = f"{val_end}+1c"
                            else:
                                attr_start = end
                        else:
                            attr_start = end
                    start = f"{end}+1c"
                else:
                    start = f"{pos}+1c"
        
        # CSS 语法高亮
        elif language == "css":
            # 高亮选择器
            start = 1.0
            while True:
                pos = text_widget.search("\\s*{\\s*", start, stopindex=tk.END, regexp=True)
                if not pos:
                    break
                selector_end = pos
                text_widget.tag_add("tag", start, selector_end)
                # 高亮属性
                prop_start = f"{pos}+1c"
                prop_end = text_widget.search("}", prop_start, stopindex=tk.END)
                if prop_end:
                    current_pos = prop_start
                    while current_pos < prop_end:
                        prop_name_end = text_widget.search(":", current_pos, stopindex=prop_end)
                        if not prop_name_end:
                            break
                        text_widget.tag_add("attribute", current_pos, prop_name_end)
                        # 高亮属性值
                        val_end = text_widget.search(";|", f"{prop_name_end}+1c", stopindex=prop_end, regexp=True)
                        if val_end:
                            text_widget.tag_add("string", f"{prop_name_end}+1c", val_end)
                            current_pos = f"{val_end}+1c"
                        else:
                            current_pos = prop_end
                    start = f"{prop_end}+1c"
                else:
                    start = f"{pos}+1c"
        
        # JavaScript 语法高亮
        elif language == "javascript":
            keywords = ["function", "var", "let", "const", "if", "else", "for", "while", "do", "switch", "case", "default", "try", "catch", "finally", "return", "break", "continue", "typeof", "instanceof", "new", "this", "true", "false", "null", "undefined"]
            
            # 高亮关键字
            for keyword in keywords:
                start = 1.0
                while True:
                    pos = text_widget.search(keyword, start, stopindex=tk.END, regexp=False)
                    if not pos:
                        break
                    end = f"{pos}+{len(keyword)}c"
                    # 确保是完整单词
                    if (pos == "1.0" or text_widget.get(f"{pos}-1c", pos) not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_") and \
                       (text_widget.get(end, f"{end}+1c") not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_"):
                        text_widget.tag_add("keyword", pos, end)
                    start = end
            
            # 高亮字符串
            start = 1.0
            while True:
                # 单引号字符串
                pos = text_widget.search("'", start, stopindex=tk.END)
                if not pos:
                    break
                end = text_widget.search("'", f"{pos}+1c", stopindex=tk.END)
                if end:
                    text_widget.tag_add("string", pos, f"{end}+1c")
                    start = f"{end}+1c"
                else:
                    start = f"{pos}+1c"
            
            # 双引号字符串
            start = 1.0
            while True:
                pos = text_widget.search('"', start, stopindex=tk.END)
                if not pos:
                    break
                end = text_widget.search('"', f"{pos}+1c", stopindex=tk.END)
                if end:
                    text_widget.tag_add("string", pos, f"{end}+1c")
                    start = f"{end}+1c"
                else:
                    start = f"{pos}+1c"
            
            # 高亮注释
            start = 1.0
            while True:
                # 单行注释
                pos = text_widget.search("//", start, stopindex=tk.END)
                if not pos:
                    break
                end = f"{pos} lineend"
                text_widget.tag_add("comment", pos, end)
                start = end
            
            # 多行注释
            start = 1.0
            while True:
                pos = text_widget.search("/*", start, stopindex=tk.END)
                if not pos:
                    break
                end = text_widget.search("*/", f"{pos}+2c", stopindex=tk.END)
                if end:
                    text_widget.tag_add("comment", pos, f"{end}+2c")
                    start = f"{end}+2c"
                else:
                    start = f"{pos}+2c"
    
    def open_browser(self):
        window_id, content = self.create_window("浏览器", 1000, 700)
        
        # 加载书签和历史记录
        self.bookmarks = load_bookmarks()
        self.history = load_history()
        
        # 地址栏
        url_frame = tk.Frame(content, bg="#f0f0f0")
        url_frame.pack(fill="x", padx=10, pady=5)
        
        self.url_var = tk.StringVar()
        self.url_var.set("https://www.google.com")
        url_entry = tk.Entry(url_frame, textvariable=self.url_var, font=("Arial", 11), width=80)
        url_entry.pack(side="left", fill="x", expand=True)
        
        # 网页显示区域
        web_frame = tk.Frame(content, bg="white", relief="sunken", bd=2)
        web_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # 状态栏
        status_label = tk.Label(content, text="就绪", bg="#f0f0f0", font=("Arial", 10))
        status_label.pack(side="bottom", fill="x", padx=10, pady=5)
        
        # 初始化网页内容
        if has_tkinterweb:
            self.webview = HtmlFrame(web_frame, horizontal_scrollbar="auto", vertical_scrollbar="auto")
            self.webview.pack(fill="both", expand=True)
            web_content = self.webview
        else:
            web_content = tk.Label(web_frame, text="浏览器功能开发中...\n\n请输入网址并点击'前往'按钮\n\n提示: 安装tkinterweb库以显示真实网页", 
                                  bg="white", font=("Arial", 12), justify="center")
            web_content.pack(expand=True)
        
        # 前往按钮
        go_button = tk.Button(url_frame, text="前往", command=lambda: self.go_to_url(url_entry, web_content, status_label))
        go_button.pack(side="left", padx=5)
        
        # 书签栏
        bookmarks_frame = tk.Frame(content, bg="#f0f0f0")
        bookmarks_frame.pack(fill="x", padx=10, pady=5)
        
        for bookmark in self.bookmarks:
            def create_bookmark_handler(url=bookmark["url"]):
                self.url_var.set(url)
                self.go_to_url(url_entry, web_content, status_label, url)
            
            btn = tk.Button(bookmarks_frame, text=bookmark["name"], command=create_bookmark_handler, 
                          bg="#e0e0e0", relief="flat")
            btn.pack(side="left", padx=5)
        
        # 菜单栏
        menu_bar = tk.Menu(content)
        
        # 文件菜单
        file_menu = tk.Menu(menu_bar, tearoff=0)
        file_menu.add_command(label="新建标签页", command=lambda: self.show_message("提示", "新建标签页功能开发中..."))
        file_menu.add_command(label="关闭标签页", command=lambda: self.close_window(window_id))
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=lambda: self.close_window(window_id))
        menu_bar.add_cascade(label="文件", menu=file_menu)
        
        # 书签菜单
        bookmarks_menu = tk.Menu(menu_bar, tearoff=0)
        for bookmark in self.bookmarks:
            def create_bookmark_menu_handler(url=bookmark["url"]):
                self.url_var.set(url)
                self.go_to_url(url_entry, web_content, status_label, url)
            bookmarks_menu.add_command(label=bookmark["name"], command=create_bookmark_menu_handler)
        bookmarks_menu.add_separator()
        bookmarks_menu.add_command(label="管理书签", command=lambda: self.manage_bookmarks())
        bookmarks_menu.add_command(label="添加当前页到书签", command=lambda: self.add_bookmark(self.url_var.get()))
        menu_bar.add_cascade(label="书签", menu=bookmarks_menu)
        
        # 历史记录菜单
        history_menu = tk.Menu(menu_bar, tearoff=0)
        for item in reversed(self.history[-10:]):  # 显示最近10条历史记录
            def create_history_menu_handler(url=item["url"]):
                self.url_var.set(url)
                self.go_to_url(url_entry, web_content, status_label, url)
            history_menu.add_command(label=f"{item['time']} - {item['url'][:50]}...", command=create_history_menu_handler)
        history_menu.add_separator()
        history_menu.add_command(label="查看全部历史记录", command=lambda: self.view_history())
        menu_bar.add_cascade(label="历史记录", menu=history_menu)
        
        # 设置菜单栏
        content.config(menu=menu_bar)
        
        # 绑定回车键
        url_entry.bind('<Return>', lambda e: self.go_to_url(url_entry, web_content, status_label))
    
    def go_to_url(self, url_entry, web_content, status_label, url=None):
        """访问指定URL"""
        if url is None:
            url = self.url_var.get()
        else:
            self.url_var.set(url)
        
        if not url.startswith("http"):
            url = "http://" + url
        
        status_label.config(text=f"正在访问: {url}")
        
        if has_tkinterweb:
            try:
                web_content.load_url(url)
                status_label.config(text=f"已加载: {url}")
                # 添加到历史记录
                add_history(url)
            except Exception as e:
                status_label.config(text=f"加载失败: {e}")
        else:
            status_label.config(text=f"正在访问: {url}")
            # 添加到历史记录
            add_history(url)
    
    def add_bookmark(self, url):
        """添加书签"""
        if not url:
            self.show_message("错误", "请先访问一个网页")
            return
        
        bookmark_name = simpledialog.askstring("添加书签", "请输入书签名称:", initialvalue=url.split("//")[-1].split("/")[0])
        if bookmark_name:
            # 检查是否已存在相同名称的书签
            for bookmark in self.bookmarks:
                if bookmark["name"] == bookmark_name:
                    self.show_message("错误", "已存在相同名称的书签")
                    return
            
            # 添加新书签
            self.bookmarks.append({"name": bookmark_name, "url": url})
            save_bookmarks(self.bookmarks)
            self.show_message("成功", f"书签 '{bookmark_name}' 添加成功!")
    
    def manage_bookmarks(self):
        """管理书签"""
        window_id, content = self.create_window("书签管理", 600, 400)
        
        # 书签列表
        bookmarks_listbox = tk.Listbox(content, font=("Arial", 11))
        bookmarks_listbox.pack(fill="both", expand=True, padx=10, pady=5)
        
        # 填充书签列表
        for bookmark in self.bookmarks:
            bookmarks_listbox.insert(tk.END, f"{bookmark['name']} - {bookmark['url']}")
        
        # 操作按钮
        button_frame = tk.Frame(content, bg="#f0f0f0")
        button_frame.pack(fill="x", padx=10, pady=5)
        
        def delete_bookmark():
            selected = bookmarks_listbox.curselection()
            if selected:
                index = selected[0]
                bookmark = self.bookmarks[index]
                if messagebox.askyesno("删除书签", f"确定要删除书签 '{bookmark['name']}' 吗?"):
                    del self.bookmarks[index]
                    save_bookmarks(self.bookmarks)
                    bookmarks_listbox.delete(index)
                    self.show_message("成功", "书签删除成功!")
        
        def edit_bookmark():
            selected = bookmarks_listbox.curselection()
            if selected:
                index = selected[0]
                bookmark = self.bookmarks[index]
                new_name = simpledialog.askstring("编辑书签", "请输入新的书签名称:", initialvalue=bookmark['name'])
                if new_name:
                    new_url = simpledialog.askstring("编辑书签", "请输入新的URL:", initialvalue=bookmark['url'])
                    if new_url:
                        self.bookmarks[index] = {"name": new_name, "url": new_url}
                        save_bookmarks(self.bookmarks)
                        bookmarks_listbox.delete(index)
                        bookmarks_listbox.insert(index, f"{new_name} - {new_url}")
                        self.show_message("成功", "书签编辑成功!")
        
        tk.Button(button_frame, text="删除书签", command=delete_bookmark).pack(side="left", padx=5)
        tk.Button(button_frame, text="编辑书签", command=edit_bookmark).pack(side="left", padx=5)
        tk.Button(button_frame, text="关闭", command=lambda: self.close_window(window_id)).pack(side="right", padx=5)
    
    def view_history(self):
        """查看历史记录"""
        window_id, content = self.create_window("历史记录", 800, 500)
        
        # 历史记录列表
        history_listbox = tk.Listbox(content, font=("Arial", 11))
        history_listbox.pack(fill="both", expand=True, padx=10, pady=5)
        
        # 填充历史记录
        for item in reversed(self.history):
            history_listbox.insert(tk.END, f"{item['time']} - {item['url']}")
        
        # 操作按钮
        button_frame = tk.Frame(content, bg="#f0f0f0")
        button_frame.pack(fill="x", padx=10, pady=5)
        
        def clear_history():
            if messagebox.askyesno("清空历史记录", "确定要清空所有历史记录吗?"):
                init_history()
                self.history = []
                history_listbox.delete(0, tk.END)
                self.show_message("成功", "历史记录已清空!")
        
        tk.Button(button_frame, text="清空历史记录", command=clear_history).pack(side="left", padx=5)
        tk.Button(button_frame, text="关闭", command=lambda: self.close_window(window_id)).pack(side="right", padx=5)
    
    def open_settings(self):
        """打开设置应用"""
        window_id, content = self.create_window("设置", 600, 500)
        
        # 笔记本式布局
        notebook = tk.ttk.Notebook(content)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 外观设置
        appearance_frame = tk.Frame(notebook, bg="#f0f0f0")
        notebook.add(appearance_frame, text="外观")
        
        # 主题设置
        theme_frame = tk.Frame(appearance_frame, bg="#f0f0f0")
        theme_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(theme_frame, text="主题:", bg="#f0f0f0", font=("Arial", 12)).pack(side="left", padx=10)
        
        theme_var = tk.StringVar(value=self.settings["theme"])
        
        def on_theme_change():
            self.settings["theme"] = theme_var.get()
            save_settings(self.settings)
            self.show_message("提示", "主题已更改，需要重启系统生效")
        
        tk.Radiobutton(theme_frame, text="深色", variable=theme_var, value="dark", command=on_theme_change, bg="#f0f0f0").pack(side="left", padx=10)
        tk.Radiobutton(theme_frame, text="浅色", variable=theme_var, value="light", command=on_theme_change, bg="#f0f0f0").pack(side="left", padx=10)
        
        # 壁纸设置
        wallpaper_frame = tk.Frame(appearance_frame, bg="#f0f0f0")
        wallpaper_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(wallpaper_frame, text="壁纸:", bg="#f0f0f0", font=("Arial", 12)).pack(side="left", padx=10)
        
        wallpaper_var = tk.StringVar(value=self.settings["wallpaper"])
        
        def on_wallpaper_change():
            self.settings["wallpaper"] = wallpaper_var.get()
            save_settings(self.settings)
            if wallpaper_var.get() == "default":
                self.settings["custom_wallpaper"] = ""
                save_settings(self.settings)
                self.set_wallpaper()
            else:
                # 选择自定义壁纸
                file_path = filedialog.askopenfilename(
                    filetypes=[("图片文件", "*.jpg;*.jpeg;*.png;*.gif;*.bmp"), ("所有文件", "*.*")]
                )
                if file_path:
                    self.settings["custom_wallpaper"] = file_path
                    save_settings(self.settings)
                    self.set_wallpaper()
                else:
                    # 如果取消选择，恢复默认
                    wallpaper_var.set("default")
                    self.settings["wallpaper"] = "default"
                    self.settings["custom_wallpaper"] = ""
                    save_settings(self.settings)
        
        tk.Radiobutton(wallpaper_frame, text="默认", variable=wallpaper_var, value="default", command=on_wallpaper_change, bg="#f0f0f0").pack(side="left", padx=10)
        tk.Radiobutton(wallpaper_frame, text="自定义", variable=wallpaper_var, value="custom", command=on_wallpaper_change, bg="#f0f0f0").pack(side="left", padx=10)
        
        # 字体大小设置
        font_frame = tk.Frame(appearance_frame, bg="#f0f0f0")
        font_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(font_frame, text="字体大小:", bg="#f0f0f0", font=("Arial", 12)).pack(side="left", padx=10)
        
        font_size_var = tk.IntVar(value=self.settings["font_size"])
        
        def on_font_size_change():
            self.settings["font_size"] = font_size_var.get()
            save_settings(self.settings)
            self.show_message("提示", "字体大小已更改，需要重启应用生效")
        
        font_size_scale = tk.Scale(font_frame, from_=8, to=20, orient="horizontal", variable=font_size_var, command=lambda _: on_font_size_change())
        font_size_scale.pack(side="left", padx=10, fill="x", expand=True)
        
        # 系统设置
        system_frame = tk.Frame(notebook, bg="#f0f0f0")
        notebook.add(system_frame, text="系统")
        
        # 自动启动设置
        auto_start_frame = tk.Frame(system_frame, bg="#f0f0f0")
        auto_start_frame.pack(fill="x", padx=10, pady=10)
        
        auto_start_var = tk.BooleanVar(value=self.settings["auto_start"])
        
        def on_auto_start_change():
            self.settings["auto_start"] = auto_start_var.get()
            save_settings(self.settings)
        
        tk.Checkbutton(auto_start_frame, text="开机自动启动", variable=auto_start_var, command=on_auto_start_change, bg="#f0f0f0").pack(side="left", padx=10)
        
        # 显示任务栏设置
        taskbar_frame = tk.Frame(system_frame, bg="#f0f0f0")
        taskbar_frame.pack(fill="x", padx=10, pady=10)
        
        taskbar_var = tk.BooleanVar(value=self.settings["show_taskbar"])
        
        def on_taskbar_change():
            self.settings["show_taskbar"] = taskbar_var.get()
            save_settings(self.settings)
            self.show_message("提示", "任务栏设置已更改，需要重启系统生效")
        
        tk.Checkbutton(taskbar_frame, text="显示任务栏", variable=taskbar_var, command=on_taskbar_change, bg="#f0f0f0").pack(side="left", padx=10)
        
        # 显示桌面图标设置
        desktop_icons_frame = tk.Frame(system_frame, bg="#f0f0f0")
        desktop_icons_frame.pack(fill="x", padx=10, pady=10)
        
        desktop_icons_var = tk.BooleanVar(value=self.settings["show_desktop_icons"])
        
        def on_desktop_icons_change():
            self.settings["show_desktop_icons"] = desktop_icons_var.get()
            save_settings(self.settings)
            self.show_message("提示", "桌面图标设置已更改，需要重启系统生效")
        
        tk.Checkbutton(desktop_icons_frame, text="显示桌面图标", variable=desktop_icons_var, command=on_desktop_icons_change, bg="#f0f0f0").pack(side="left", padx=10)
        
        # 关于设置
        about_frame = tk.Frame(notebook, bg="#f0f0f0")
        notebook.add(about_frame, text="关于")
        
        tk.Label(about_frame, text="Soso OS 3", font=("Arial", 24, "bold"), bg="#f0f0f0").pack(pady=20)
        tk.Label(about_frame, text="版本: 1.3", bg="#f0f0f0", font=("Arial", 12)).pack(pady=5)
        tk.Label(about_frame, text="一个基于Python的模拟操作系统", bg="#f0f0f0", font=("Arial", 12)).pack(pady=5)
        tk.Label(about_frame, text="© 2026 Soso OS Team", bg="#f0f0f0", font=("Arial", 10)).pack(pady=20)
        
        if self.settings.get("developer_mode", False):
            developer_frame = tk.Frame(notebook, bg="#f0f0f0")
            notebook.add(developer_frame, text="开发者选项")
            
            tk.Label(developer_frame, text="开发者选项", font=("Arial", 18, "bold"), bg="#f0f0f0").pack(pady=20)
            
            tk.Button(developer_frame, text="蓝屏测试", font=("Arial", 12), 
                      command=self.blue_screen_of_death, bg="#e81123", fg="white",
                      relief="flat", padx=20, pady=10).pack(pady=10)
            
            tk.Label(developer_frame, text="⚠️ 这些选项仅供测试使用", bg="#f0f0f0", font=("Arial", 10), fg="gray").pack(pady=20)
    
    def open_image_viewer(self):
        window_id, content = self.create_window("图片打开器", 800, 600)
        
        # 创建图片标签
        image_label = tk.Label(content, bg="white", relief="sunken")
        image_label.pack(fill="both", expand=True, padx=10, pady=5)
        
        status_label = tk.Label(content, text="就绪", bg="#f0f0f0", font=("Arial", 10))
        status_label.pack(side="bottom", fill="x", padx=10, pady=5)
        
        # 存储当前图片引用
        current_photo = None
        
        def load_image():
            nonlocal current_photo
            file_path = filedialog.askopenfilename(
                filetypes=[("图片文件", "*.jpg;*.jpeg;*.png;*.gif;*.bmp"), ("所有文件", "*.*")]
            )
            if file_path:
                try:
                    status_label.config(text=f"正在加载: {file_path}")
                    # 加载和处理图片
                    image = Image.open(file_path)
                    
                    # 获取窗口尺寸
                    window_width = content.winfo_width() - 20
                    window_height = content.winfo_height() - 60
                    
                    if image.width > window_width or image.height > window_height:
                        # 保持宽高比
                        ratio = min(window_width / image.width, window_height / image.height)
                        new_width = int(image.width * ratio)
                        new_height = int(image.height * ratio)
                        image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    
                    # 释放旧图片引用
                    if current_photo:
                        current_photo = None
                    
                    photo = ImageTk.PhotoImage(image)
                    image_label.config(image=photo)
                    image_label.image = photo  # 保持引用
                    current_photo = photo  # 存储引用
                    status_label.config(text=f"已加载: {os.path.basename(file_path)}")
                except Exception as e:
                    status_label.config(text=f"加载失败: {e}")
        
        control_frame = tk.Frame(content, bg="#f0f0f0")
        control_frame.pack(fill="x", padx=10, pady=5)
        
        open_button = tk.Button(control_frame, text="打开图片", command=load_image)
        open_button.pack(side="left", padx=5)
        
        # 立即显示选择文件的提示
        image_label.config(text="点击'打开图片'按钮选择图片文件", font=("Arial", 12))
    
    def show_login_screen(self):
        """显示登录界面"""
        # 加载用户数据
        self.users = load_users()
        
        # 创建登录界面容器
        self.login_frame = tk.Frame(self.root, bg="#1a1a1a")
        self.login_frame.place(x=0, y=0, relwidth=1, relheight=1)
        
        # 登录窗口
        login_window = tk.Frame(self.login_frame, bg="#2d2d2d", width=400, height=320, relief="raised", bd=2)
        login_window.place(relx=0.5, rely=0.5, anchor="center")
        
        # 标题
        title_label = tk.Label(login_window, text="Soso OS 登录", font=("Arial", 24, "bold"), bg="#2d2d2d", fg="white")
        title_label.pack(pady=20)
        
        # 用户选择
        user_frame = tk.Frame(login_window, bg="#2d2d2d")
        user_frame.pack(pady=10, padx=50, fill="x")
        user_label = tk.Label(user_frame, text="用户:", bg="#2d2d2d", fg="white", font=("Arial", 12))
        user_label.pack(side="left", padx=10)
        
        # 创建用户下拉菜单
        self.user_var = tk.StringVar()
        user_names = [user["username"] for user in self.users]
        self.user_var.set(user_names[0])  # 默认选择第一个用户
        
        self.user_menu = tk.OptionMenu(user_frame, self.user_var, *user_names)
        self.user_menu.config(bg="#3d3d3d", fg="white", font=("Arial", 12), relief="flat", width=20)
        self.user_menu.pack(side="left", fill="x", expand=True, padx=10)
        
        # 密码输入
        password_frame = tk.Frame(login_window, bg="#2d2d2d")
        password_frame.pack(pady=10, padx=50, fill="x")
        password_label = tk.Label(password_frame, text="密码:", bg="#2d2d2d", fg="white", font=("Arial", 12))
        password_label.pack(side="left", padx=10)
        self.password_entry = tk.Entry(password_frame, bg="#3d3d3d", fg="white", font=("Arial", 12), relief="flat", show="*")
        self.password_entry.pack(side="left", fill="x", expand=True, padx=10)
        
        # 根据选择的用户自动填充默认密码
        def on_user_change(*args):
            selected_user = self.user_var.get()
            for user in self.users:
                if user["username"] == selected_user:
                    self.password_entry.delete(0, tk.END)
                    self.password_entry.insert(0, user["password"])
                    break
        
        self.user_var.trace("w", on_user_change)
        on_user_change()  # 初始化默认密码
        
        # 登录按钮
        login_button = tk.Button(login_window, text="登录", bg="#4a4a4a", fg="white", font=("Arial", 12), relief="flat", 
                               command=self.login)
        login_button.pack(pady=20, padx=50, fill="x")
        
        # 绑定回车键登录
        self.root.bind('<Return>', lambda e: self.login())
    
    def login(self):
        """登录逻辑"""
        username = self.user_var.get()
        password = self.password_entry.get()
        
        # 验证用户
        for user in self.users:
            if user["username"] == username and user["password"] == password:
                # 登录成功，存储用户信息
                self.current_user = user
                self.desktop_path = user["desktop_path"]
                
                # 销毁登录界面，初始化系统
                self.login_frame.destroy()
                self.init_system()
                return
        
        # 登录失败，显示错误信息
        error_label = tk.Label(self.login_frame, text="用户名或密码错误", bg="#1a1a1a", fg="red", font=("Arial", 12))
        error_label.place(relx=0.5, rely=0.7, anchor="center")
        self.root.after(2000, error_label.destroy)
    
    def init_system(self):
        """初始化系统"""
        # 根据主题设置颜色
        if self.settings["theme"] == "dark":
            bg_color = "#0f0f0f"
        else:
            bg_color = "#f8f9fa"
        
        # 主容器（用于放置图标和窗口）
        self.main_container = tk.Frame(self.root, bg=bg_color)
        self.main_container.pack(fill="both", expand=True)
        
        # 直接在主容器上设置壁纸
        self.set_wallpaper()
        
        # 图标层（在壁纸之上）
        self.desktop = tk.Frame(self.main_container, bg=bg_color)
        self.desktop.place(x=0, y=0, relwidth=1, relheight=1)
        
        # 窗口层（在图标之上）
        self.window_container = tk.Frame(self.main_container, bg=bg_color)
        self.window_container.place(x=0, y=0, relwidth=1, relheight=1)
        
        # 确保图层顺序：壁纸 < 图标层 < 窗口层
        self.desktop.lift()  # 图标层在壁纸之上
        self.window_container.lift(self.desktop)  # 窗口层在图标层之上
        
        # 创建顶部菜单栏
        self.menu_bar = tk.Menu(self.root)
        self.root.config(menu=self.menu_bar)
        
        # 文件菜单
        self.file_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="文件", menu=self.file_menu)
        self.file_menu.add_command(label="新建文件夹", command=self.create_new_folder)
        self.file_menu.add_command(label="新建文件", command=self.create_new_file)
        self.file_menu.add_separator()
        self.file_menu.add_command(label="退出", command=self.shutdown)
        
        # 编辑菜单
        self.edit_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="编辑", menu=self.edit_menu)
        self.edit_menu.add_command(label="复制", command=self.copy)
        self.edit_menu.add_command(label="粘贴", command=self.paste)
        
        # 查看菜单
        self.view_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="查看", menu=self.view_menu)
        self.view_menu.add_command(label="刷新", command=self.refresh)
        
        # 帮助菜单
        self.help_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="帮助", menu=self.help_menu)
        self.help_menu.add_command(label="关于", command=self.about)
        self.help_menu.add_separator()
        self.help_menu.add_command(label="蓝屏测试", command=self.blue_screen_of_death)
        
        # 创建任务栏（在窗口之上）
        self.taskbar = tk.Frame(self.root, height=48, bg="#1e1e1e", relief="flat")
        self.taskbar.pack(side="bottom", fill="x")
        
        # 加载图标图片
        icon_path = os.path.join(current_dir, "tb", "soso tb.png")
        self.icon_image = Image.open(icon_path)
        self.icon_image = self.icon_image.resize((28, 28), Image.Resampling.LANCZOS)
        self.icon_photo = ImageTk.PhotoImage(self.icon_image)
        
        # 任务栏左侧区域
        self.taskbar_left = tk.Frame(self.taskbar, bg="#1e1e1e")
        self.taskbar_left.pack(side="left")
        
        # 开始按钮（使用图片）
        self.start_button = tk.Button(self.taskbar_left, image=self.icon_photo, 
                                      bg="#1e1e1e", relief="flat", command=self.toggle_start_menu)
        self.start_button.pack(side="left", padx=10, pady=10)
        
        # 任务栏中间区域（窗口列表，居中显示）
        self.taskbar_center = tk.Frame(self.taskbar, bg="#1e1e1e")
        self.taskbar_center.pack(side="left", fill="x", expand=True)
        
        # 创建居中的容器
        self.taskbar_center_inner = tk.Frame(self.taskbar_center, bg="#1e1e1e")
        self.taskbar_center_inner.pack(side="top", anchor="center", pady=5)
        
        # 任务栏右侧区域
        self.taskbar_right = tk.Frame(self.taskbar, bg="#1e1e1e")
        self.taskbar_right.pack(side="right")
        
        # 系统托盘区域
        self.systray = tk.Frame(self.taskbar_right, bg="#1e1e1e")
        self.systray.pack(side="right", padx=10)
        
        # 系统托盘图标
        systray_icons = ["🔗", "🔊", "🔋", "🌐"]
        for icon in systray_icons:
            icon_label = tk.Label(self.systray, text=icon, bg="#1e1e1e", fg="white", font=("Segoe UI", 12), cursor="hand2")
            icon_label.pack(side="right", padx=8)
        
        # 通知中心按钮
        self.notification_icon = tk.Label(self.taskbar_right, text="🔔", bg="#1e1e1e", fg="white", font=("Segoe UI", 12), cursor="hand2")
        self.notification_icon.pack(side="right", padx=10)
        self.notification_icon.bind("<Button-1>", lambda e: self.open_notification_center())
        
        # 时间显示
        self.time_label = tk.Label(self.taskbar_right, text="", bg="#1e1e1e", fg="white", font=("Segoe UI", 11))
        self.time_label.pack(side="right", padx=15, pady=5)
        self.update_time()
        
        # 开始菜单（在任务栏之上）
        self.start_menu = tk.Frame(self.root, width=300, height=400, bg="#2d2d2d", relief="raised")
        
        # 初始化桌面图标
        self.init_desktop_icons()
        
        # 创建桌面右键菜单
        self.desktop_context_menu = tk.Menu(self.root, tearoff=0, bg="#1f1f1f", fg="white", font=('Segoe UI', 10))
        self.desktop_context_menu.add_command(label="新建文件夹", command=self.create_new_folder, background="#1f1f1f", foreground="white", font=('Segoe UI', 10))
        self.desktop_context_menu.add_command(label="刷新", command=self.refresh_desktop, background="#1f1f1f", foreground="white", font=('Segoe UI', 10))
        self.desktop_context_menu.add_command(label="查看", command=lambda: self.show_message("查看", "查看选项开发中..."), background="#1f1f1f", foreground="white", font=('Segoe UI', 10))
        self.desktop_context_menu.add_command(label="个性化", command=self.open_settings, background="#1f1f1f", foreground="white", font=('Segoe UI', 10))
        
        # 绑定桌面右键菜单
        self.desktop.bind("<Button-3>", self.show_desktop_context_menu)
        
        # 窗口管理
        self.windows = {}  # 存储所有窗口
        self.window_counter = 0
        self.active_window = None
        
        # 开机动画（在最顶层）
        self.boot_animation()
    
    def set_wallpaper(self):
        """设置壁纸"""
        try:
            # 根据设置选择壁纸路径
            if self.settings["wallpaper"] == "custom" and self.settings["custom_wallpaper"]:
                wallpaper_path = self.settings["custom_wallpaper"]
            else:
                wallpaper_path = os.path.join(current_dir, "bg.png")
            
            if os.path.exists(wallpaper_path):
                # 加载壁纸图片
                image = Image.open(wallpaper_path)
                
                # 调整图片大小以适应屏幕
                image = image.resize((self.screen_width, self.screen_height), Image.Resampling.LANCZOS)
                
                # 创建PhotoImage对象
                self.wallpaper_photo = ImageTk.PhotoImage(image)
                
                # 创建标签来显示壁纸
                if hasattr(self, 'wallpaper_label') and self.wallpaper_label.winfo_exists():
                    self.wallpaper_label.config(image=self.wallpaper_photo)
                    self.wallpaper_label.image = self.wallpaper_photo  # 保持引用
                else:
                    self.wallpaper_label = tk.Label(self.main_container, image=self.wallpaper_photo)
                    self.wallpaper_label.place(x=0, y=0, relwidth=1, relheight=1)
                    self.wallpaper_label.lower()  # 确保壁纸在最底层
            else:
                # 如果壁纸文件不存在，使用默认背景色
                if self.settings["theme"] == "dark":
                    self.main_container.config(bg="#2d2d2d")
                else:
                    self.main_container.config(bg="#f0f0f0")
        except Exception as e:
            print(f"设置壁纸失败: {e}")
            # 如果设置壁纸失败，使用默认背景色
            if self.settings["theme"] == "dark":
                self.main_container.config(bg="#2d2d2d")
            else:
                self.main_container.config(bg="#f0f0f0")
    
    def show_notification(self, title, message, duration=3000, icon="ℹ️"):
        """显示系统通知"""
        # 创建通知
        notification_id = self.create_notification(title, message, icon)
        
        # 添加到通知列表
        self.notifications.append({
            "id": notification_id,
            "title": title,
            "message": message,
            "time": time.strftime("%H:%M:%S"),
            "icon": icon
        })
        
        # 3秒后自动移除通知
        self.root.after(duration, lambda: self.remove_notification(notification_id))
        
        return notification_id
    
    def create_notification(self, title, message, icon):
        """创建通知窗口"""
        notification_id = f"notification_{self.notification_counter}"
        self.notification_counter += 1
        
        # 计算通知位置（从屏幕右上角开始，依次向下排列）
        notification_width = 300
        notification_height = 100
        x = self.screen_width - notification_width - 20
        
        # 找到合适的y坐标
        y = 20
        for pos in self.notification_positions:
            y = max(y, pos[1] + pos[3] + 10)
        
        # 创建通知窗口
        notification_frame = tk.Frame(self.root, bg="#2d2d2d", relief="raised", bd=2)
        notification_frame.place(x=x, y=y, width=notification_width, height=notification_height)
        notification_frame.lift()  # 确保在最顶层
        
        # 记录通知位置
        self.notification_positions.append((x, y, notification_width, notification_height))
        
        # 通知内容
        icon_label = tk.Label(notification_frame, text=icon, font=("Arial", 24), bg="#2d2d2d", fg="white")
        icon_label.pack(side="left", padx=10, pady=10)
        
        content_frame = tk.Frame(notification_frame, bg="#2d2d2d")
        content_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        
        title_label = tk.Label(content_frame, text=title, font=("Arial", 12, "bold"), bg="#2d2d2d", fg="white")
        title_label.pack(anchor="w")
        
        message_label = tk.Label(content_frame, text=message, font=("Arial", 10), bg="#2d2d2d", fg="#cccccc", wraplength=200)
        message_label.pack(anchor="w", pady=(5, 0))
        
        # 关闭按钮
        close_btn = tk.Button(notification_frame, text="×", bg="#2d2d2d", fg="white", relief="flat", width=2,
                             command=lambda: self.remove_notification(notification_id))
        close_btn.pack(side="top", anchor="ne", padx=5, pady=5)
        
        # 存储通知信息
        setattr(self, notification_id, notification_frame)
        
        # 通知动画：从右侧滑入
        def animate_in():
            current_x = x + notification_width
            steps = 20
            current_step = 0
            
            def step():
                nonlocal current_step, current_x
                if current_step < steps:
                    progress = current_step / steps
                    new_x = x + notification_width * (1 - progress)
                    notification_frame.place(x=new_x, y=y, width=notification_width, height=notification_height)
                    current_step += 1
                    self.root.after(10, step)
            
            step()
        
        animate_in()
        
        return notification_id
    
    def remove_notification(self, notification_id):
        """移除通知"""
        if hasattr(self, notification_id):
            notification_frame = getattr(self, notification_id)
            if notification_frame.winfo_exists():
                # 通知动画：向右侧滑出
                x, y, width, height = notification_frame.winfo_x(), notification_frame.winfo_y(), notification_frame.winfo_width(), notification_frame.winfo_height()
                
                def animate_out():
                    current_x = x
                    steps = 15
                    current_step = 0
                    
                    def step():
                        nonlocal current_step, current_x
                        if current_step < steps:
                            progress = current_step / steps
                            new_x = x + width * progress
                            notification_frame.place(x=new_x, y=y, width=width, height=height)
                            current_step += 1
                            self.root.after(10, step)
                        else:
                            # 动画完成，销毁通知
                            notification_frame.destroy()
                            # 从位置列表中移除
                            for i, pos in enumerate(self.notification_positions):
                                if pos[1] == y:
                                    self.notification_positions.pop(i)
                                    break
                            # 重新排列剩余通知
                            self.rearrange_notifications()
                    
                    step()
                
                animate_out()
            delattr(self, notification_id)
    
    def rearrange_notifications(self):
        """重新排列通知位置"""
        notification_width = 300
        notification_height = 100
        x = self.screen_width - notification_width - 20
        y = 20
        
        # 更新位置列表
        new_positions = []
        for i, pos in enumerate(self.notification_positions):
            new_positions.append((x, y, notification_width, notification_height))
            y += notification_height + 10
        
        self.notification_positions = new_positions
        
        # 更新通知窗口位置
        for i, (x, y, width, height) in enumerate(self.notification_positions):
            # 这里简化处理，实际应该根据通知ID找到对应的窗口
            pass
    
    def open_notification_center(self):
        """打开通知中心"""
        if self.notification_center and self.notification_center.winfo_exists():
            # 如果通知中心已存在，销毁它
            self.notification_center.destroy()
            self.notification_center = None
            return
        
        # 创建通知中心窗口
        center_width = 360
        center_height = 500
        x = self.screen_width - center_width - 10
        y = 10
        
        self.notification_center = tk.Frame(self.root, bg="#1f1f1f", relief="flat", bd=0, highlightthickness=0)
        self.notification_center.place(x=x, y=y, width=center_width, height=center_height)
        self.notification_center.lift()  # 确保在最顶层
        
        # 快速设置面板
        quick_settings_frame = tk.Frame(self.notification_center, bg="#2a2a2a")
        quick_settings_frame.pack(fill="x", pady=(10, 5), padx=10)
        
        # 快速设置标题
        quick_settings_label = tk.Label(quick_settings_frame, text="快速设置", font=("Segoe UI", 12, "bold"), bg="#2a2a2a", fg="white")
        quick_settings_label.pack(anchor="w", pady=(5, 10))
        
        # 快速设置网格
        settings_grid = tk.Frame(quick_settings_frame, bg="#2a2a2a")
        settings_grid.pack(fill="x")
        
        # 快速设置按钮
        quick_settings = [
            {"icon": "🌐", "name": "网络"},
            {"icon": "🔊", "name": "音量"},
            {"icon": "🔋", "name": "电池"},
            {"icon": "💡", "name": "亮度"},
            {"icon": "🔔", "name": "通知"},
            {"icon": "⌨️", "name": "键盘"},
            {"icon": "📱", "name": "蓝牙"},
            {"icon": "⚙️", "name": "设置"}
        ]
        
        for i, setting in enumerate(quick_settings):
            row = i // 4
            col = i % 4
            setting_frame = tk.Frame(settings_grid, bg="#2a2a2a")
            setting_frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            
            setting_icon = tk.Label(setting_frame, text=setting["icon"], font=("Segoe UI", 16), bg="#2a2a2a", fg="white")
            setting_icon.pack()
            
            setting_name = tk.Label(setting_frame, text=setting["name"], font=("Segoe UI", 9), bg="#2a2a2a", fg="white")
            setting_name.pack(pady=(5, 0))
        
        # 分隔线
        separator = tk.Frame(self.notification_center, height=1, bg="#333333")
        separator.pack(fill="x", pady=5, padx=10)
        
        # 通知面板
        notifications_frame = tk.Frame(self.notification_center, bg="#1f1f1f")
        notifications_frame.pack(fill="both", expand=True, pady=(5, 10), padx=10)
        
        # 通知标题和清空按钮
        notifications_header = tk.Frame(notifications_frame, bg="#1f1f1f")
        notifications_header.pack(fill="x", pady=(0, 10))
        
        notifications_label = tk.Label(notifications_header, text="通知", font=("Segoe UI", 12, "bold"), bg="#1f1f1f", fg="white")
        notifications_label.pack(side="left")
        
        clear_btn = tk.Button(notifications_header, text="清空所有", bg="#1f1f1f", fg="white", relief="flat", font=("Segoe UI", 10),
                             command=lambda: self.clear_all_notifications())
        clear_btn.pack(side="right")
        
        # 通知列表
        notification_list = tk.Listbox(notifications_frame, bg="#1f1f1f", fg="white", font=("Segoe UI", 10),
                                     selectbackground="#333333", selectforeground="white", bd=0, highlightthickness=0)
        notification_list.pack(fill="both", expand=True)
        
        # 填充通知列表
        if not self.notifications:
            notification_list.insert(tk.END, "  无通知")
            notification_list.config(fg="#888888")
        else:
            for notification in reversed(self.notifications):
                notification_list.insert(tk.END, f"[{notification['time']}] {notification['title']}")
                notification_list.insert(tk.END, f"    {notification['message']}")
                notification_list.insert(tk.END, "")
    
    def clear_all_notifications(self):
        """清空所有通知"""
        # 清空通知列表
        self.notifications = []
        
        # 显示清空成功通知
        self.show_notification("通知中心", "所有通知已清空", icon="🗑️")
        
        # 重新打开通知中心以更新显示
        if self.notification_center and self.notification_center.winfo_exists():
            self.notification_center.destroy()
            self.open_notification_center()
    
    def show_desktop_context_menu(self, event):
        """显示桌面右键菜单"""
        try:
            self.desktop_context_menu.post(event.x_root, event.y_root)
        except Exception as e:
            print(f"显示桌面右键菜单失败: {e}")
    
    def refresh_desktop(self):
        """刷新桌面"""
        # 重新初始化桌面图标
        self.init_desktop_icons()
        # 显示刷新成功通知
        self.show_notification("桌面", "桌面已刷新", icon="🔄")
    
    def get_system_resources(self):
        """获取系统资源使用情况"""
        if has_psutil:
            # 使用psutil获取真实数据
            cpu_percent = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
            return cpu_percent, memory_percent, disk_percent
        else:
            # 生成模拟数据
            cpu_percent = random.uniform(10, 60)
            memory_percent = random.uniform(30, 80)
            disk_percent = random.uniform(20, 70)
            return cpu_percent, memory_percent, disk_percent
    
    def open_task_manager(self):
        """打开任务管理器"""
        window_id, content = self.create_window("任务管理器", 800, 600)
        
        # 笔记本式布局
        notebook = tk.ttk.Notebook(content)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 性能选项卡
        performance_frame = tk.Frame(notebook, bg="#f0f0f0")
        notebook.add(performance_frame, text="性能")
        
        # CPU使用率
        cpu_frame = tk.Frame(performance_frame, bg="#f0f0f0")
        cpu_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(cpu_frame, text="CPU使用率:", bg="#f0f0f0", font=("Arial", 12)).pack(side="left", padx=10)
        self.cpu_var = tk.StringVar(value="0%")
        tk.Label(cpu_frame, textvariable=self.cpu_var, bg="#f0f0f0", font=("Arial", 12, "bold")).pack(side="left", padx=10)
        
        # CPU使用率进度条
        self.cpu_bar = tk.ttk.Progressbar(cpu_frame, length=400, mode="determinate")
        self.cpu_bar.pack(side="left", padx=10, fill="x", expand=True)
        
        # 内存使用率
        memory_frame = tk.Frame(performance_frame, bg="#f0f0f0")
        memory_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(memory_frame, text="内存使用率:", bg="#f0f0f0", font=("Arial", 12)).pack(side="left", padx=10)
        self.memory_var = tk.StringVar(value="0%")
        tk.Label(memory_frame, textvariable=self.memory_var, bg="#f0f0f0", font=("Arial", 12, "bold")).pack(side="left", padx=10)
        
        # 内存使用率进度条
        self.memory_bar = tk.ttk.Progressbar(memory_frame, length=400, mode="determinate")
        self.memory_bar.pack(side="left", padx=10, fill="x", expand=True)
        
        # 磁盘使用率
        disk_frame = tk.Frame(performance_frame, bg="#f0f0f0")
        disk_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(disk_frame, text="磁盘使用率:", bg="#f0f0f0", font=("Arial", 12)).pack(side="left", padx=10)
        self.disk_var = tk.StringVar(value="0%")
        tk.Label(disk_frame, textvariable=self.disk_var, bg="#f0f0f0", font=("Arial", 12, "bold")).pack(side="left", padx=10)
        
        # 磁盘使用率进度条
        self.disk_bar = tk.ttk.Progressbar(disk_frame, length=400, mode="determinate")
        self.disk_bar.pack(side="left", padx=10, fill="x", expand=True)
        
        # 进程选项卡
        processes_frame = tk.Frame(notebook, bg="#f0f0f0")
        notebook.add(processes_frame, text="进程")
        
        # 进程列表
        process_list = tk.Listbox(processes_frame, font=("Arial", 10))
        process_list.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 填充进程列表
        if has_psutil:
            for proc in psutil.process_iter(['name', 'cpu_percent', 'memory_percent']):
                try:
                    process_list.insert(tk.END, f"{proc.info['name']} - CPU: {proc.info['cpu_percent']:.1f}% - 内存: {proc.info['memory_percent']:.1f}%")
                except:
                    pass
        else:
            # 模拟进程数据
            processes = ["System", "explorer.exe", "chrome.exe", "python.exe", "svchost.exe"]
            for process in processes:
                cpu = random.uniform(0, 10)
                memory = random.uniform(0, 5)
                process_list.insert(tk.END, f"{process} - CPU: {cpu:.1f}% - 内存: {memory:.1f}%")
        
        # 系统信息选项卡
        system_frame = tk.Frame(notebook, bg="#f0f0f0")
        notebook.add(system_frame, text="系统信息")
        
        # 系统信息内容
        info_text = tk.Text(system_frame, font=("Arial", 10), bg="#f0f0f0", wrap="word")
        info_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 填充系统信息
        info_text.insert(tk.END, "系统信息:\n\n")
        info_text.insert(tk.END, f"操作系统: {os.name}\n")
        info_text.insert(tk.END, f"当前目录: {os.getcwd()}\n")
        info_text.insert(tk.END, f"Python版本: {os.sys.version}\n")
        
        if has_psutil:
            info_text.insert(tk.END, f"CPU核心数: {psutil.cpu_count()}\n")
            memory = psutil.virtual_memory()
            info_text.insert(tk.END, f"总内存: {memory.total / 1024**3:.2f} GB\n")
            info_text.insert(tk.END, f"可用内存: {memory.available / 1024**3:.2f} GB\n")
            disk = psutil.disk_usage('/')
            info_text.insert(tk.END, f"总磁盘空间: {disk.total / 1024**3:.2f} GB\n")
            info_text.insert(tk.END, f"可用磁盘空间: {disk.free / 1024**3:.2f} GB\n")
        
        info_text.config(state=tk.DISABLED)
        
        # 开始更新系统资源使用情况
        self.update_system_resources(window_id)
    
    def update_system_resources(self, window_id):
        """更新系统资源使用情况"""
        if window_id not in self.windows:
            return
        
        try:
            # 获取系统资源使用情况
            cpu_percent, memory_percent, disk_percent = self.get_system_resources()
            
            # 更新显示
            self.cpu_var.set(f"{cpu_percent:.1f}%")
            self.cpu_bar['value'] = cpu_percent
            
            self.memory_var.set(f"{memory_percent:.1f}%")
            self.memory_bar['value'] = memory_percent
            
            self.disk_var.set(f"{disk_percent:.1f}%")
            self.disk_bar['value'] = disk_percent
            
            # 设置进度条颜色
            def set_bar_color(bar, value):
                if value < 50:
                    bar['style'] = 'TProgressbar'
                elif value < 80:
                    bar['style'] = 'Warning.TProgressbar'
                else:
                    bar['style'] = 'Error.TProgressbar'
            
            # 配置进度条样式
            style = tk.ttk.Style()
            style.configure('TProgressbar', background='#4CAF50')
            style.configure('Warning.TProgressbar', background='#FFC107')
            style.configure('Error.TProgressbar', background='#F44336')
            
            set_bar_color(self.cpu_bar, cpu_percent)
            set_bar_color(self.memory_bar, memory_percent)
            set_bar_color(self.disk_bar, disk_percent)
            
            # 1秒后再次更新
            self.root.after(1000, lambda: self.update_system_resources(window_id))
        except Exception as e:
            print(f"更新系统资源失败: {e}")
    
    def open_app_store(self):
        """打开应用商店"""
        window_id, content = self.create_window("应用商店", 900, 600)
        
        # 加载应用数据
        self.apps = load_apps()
        
        # 左侧应用列表
        left_frame = tk.Frame(content, bg="#f0f0f0", width=250)
        left_frame.pack(side="left", fill="y")
        
        # 应用列表
        app_list = tk.Listbox(left_frame, font=("Arial", 11))
        app_list.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 填充应用列表
        for app in self.apps:
            app_list.insert(tk.END, f"{app['icon']} {app['name']}")
        
        # 右侧应用详情
        right_frame = tk.Frame(content, bg="#f0f0f0")
        right_frame.pack(side="right", fill="both", expand=True)
        
        # 应用图标
        app_icon_label = tk.Label(right_frame, text="", font=("Arial", 48), bg="#f0f0f0")
        app_icon_label.pack(pady=20)
        
        # 应用名称
        app_name_label = tk.Label(right_frame, text="请选择一个应用", font=("Arial", 20, "bold"), bg="#f0f0f0")
        app_name_label.pack(pady=10)
        
        # 应用版本
        app_version_label = tk.Label(right_frame, text="", font=("Arial", 12), bg="#f0f0f0")
        app_version_label.pack(pady=5)
        
        # 应用大小
        app_size_label = tk.Label(right_frame, text="", font=("Arial", 12), bg="#f0f0f0")
        app_size_label.pack(pady=5)
        
        # 应用描述
        app_description_label = tk.Label(right_frame, text="", font=("Arial", 12), bg="#f0f0f0", wraplength=500, justify="left")
        app_description_label.pack(pady=10, padx=20)
        
        # 安装/卸载按钮
        install_button = tk.Button(right_frame, text="", font=("Arial", 12, "bold"), width=20, height=2)
        install_button.pack(pady=20)
        
        # 选中应用时更新详情
        def on_app_select(event):
            selected = app_list.curselection()
            if selected:
                index = selected[0]
                app = self.apps[index]
                
                # 更新应用详情
                app_icon_label.config(text=app['icon'])
                app_name_label.config(text=app['name'])
                app_version_label.config(text=f"版本: {app['version']}")
                app_size_label.config(text=f"大小: {app['size']}")
                app_description_label.config(text=app['description'])
                
                # 更新按钮状态
                if app['status'] == "installed":
                    install_button.config(text="卸载", bg="#f44336", fg="white", command=lambda: self.uninstall_app(index, app_list, install_button))
                else:
                    install_button.config(text="安装", bg="#4CAF50", fg="white", command=lambda: self.install_app(index, app_list, install_button))
        
        app_list.bind("<<ListboxSelect>>", on_app_select)
        
        # 自动选择第一个应用
        if self.apps:
            app_list.select_set(0)
            app_list.event_generate("<<ListboxSelect>>")
    
    def open_soso_game(self):
        """打开Soso Game游戏中心"""
        window_id, content = self.create_window("Soso Game", 800, 600)
        
        # 游戏文件夹路径
        game_folder = os.path.join(project_root, "C", "Soso Game")
        
        # 确保游戏文件夹存在
        if not os.path.exists(game_folder):
            tk.Label(content, text="游戏文件夹不存在!", font=("Arial", 16), bg="#f0f0f0").pack(pady=20)
            return
        
        # 获取所有游戏文件夹
        try:
            games = [d for d in os.listdir(game_folder) if os.path.isdir(os.path.join(game_folder, d))]
            games.sort()
        except Exception as e:
            tk.Label(content, text=f"读取游戏列表失败: {e}", font=("Arial", 16), bg="#f0f0f0").pack(pady=20)
            return
        
        # 如果没有游戏
        if not games:
            tk.Label(content, text="没有找到任何游戏!", font=("Arial", 16), bg="#f0f0f0").pack(pady=20)
            return
        
        # 创建游戏列表容器
        list_frame = tk.Frame(content, bg="#f0f0f0")
        list_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 标题
        tk.Label(list_frame, text="游戏列表", font=("Arial", 20, "bold"), bg="#f0f0f0").pack(pady=10)
        
        # 创建游戏按钮
        for game_name in games:
            game_path = os.path.join(game_folder, game_name)
            
            # 查找游戏文件夹中的PY文件
            py_files = [f for f in os.listdir(game_path) if f.endswith('.py') and os.path.isfile(os.path.join(game_path, f))]
            
            if py_files:
                # 使用第一个PY文件作为启动文件
                game_file = os.path.join(game_path, py_files[0])
                
                def launch_game(game_file=game_file, game_name=game_name):
                    try:
                        # 在新窗口中运行游戏
                        subprocess.Popen(['python', game_file])
                        self.show_notification("启动游戏", f"正在启动 {game_name}...")
                    except Exception as e:
                        self.show_message("错误", f"启动游戏失败: {e}")
                
                # 创建游戏按钮
                game_btn = tk.Button(list_frame, text=f"🎮 {game_name}", font=("Arial", 14), 
                                   bg="#4CAF50", fg="white", relief="flat", padx=20, pady=10,
                                   command=launch_game)
                game_btn.pack(fill="x", pady=5, padx=10)
            else:
                # 没有PY文件
                tk.Label(list_frame, text=f"🎮 {game_name} (无可用游戏文件)", 
                        font=("Arial", 14), bg="#f0f0f0", fg="gray").pack(fill="x", pady=5, padx=10)

    def open_soso_ai(self):
        """打开Soso AI应用"""
        # Soso AI 的路径
        soso_ai_path = os.path.join(current_dir, "SosoAI", "Soso _Ai.py")
        
        if not os.path.exists(soso_ai_path):
            self.show_message("错误", "Soso AI 应用未找到!")
            return
        
        try:
            # 在新进程中启动 Soso AI
            subprocess.Popen(['python', soso_ai_path])
            self.show_notification("启动应用", "正在启动 Soso AI...")
        except Exception as e:
            self.show_message("错误", f"启动 Soso AI 失败: {e}")

    def install_app(self, index, app_list, install_button):
        """安装应用"""
        app = self.apps[index]
        
        # 模拟安装过程
        install_button.config(text="安装中...", state="disabled")
        
        def simulate_install():
            # 模拟安装进度
            for i in range(1, 11):
                install_button.config(text=f"安装中... {i*10}%")
                self.root.update()
                time.sleep(0.2)
            
            # 创建应用目录
            app_dir = os.path.join(self.desktop_path, "..", "Applications", app['id'])
            os.makedirs(app_dir, exist_ok=True)
            
            # 更新应用路径
            app['path'] = app_dir
            app['status'] = "installed"
            save_apps(self.apps)
            
            install_button.config(text="卸载", bg="#f44336", fg="white", state="normal", command=lambda: self.uninstall_app(index, app_list, install_button))
            
            # 显示安装成功通知
            self.show_notification("应用商店", f"应用 {app['name']} 安装成功!")
        
        # 在新线程中执行安装过程
        threading.Thread(target=simulate_install, daemon=True).start()
    
    def uninstall_app(self, index, app_list, install_button):
        """卸载应用"""
        app = self.apps[index]
        
        if messagebox.askyesno("卸载应用", f"确定要卸载 {app['name']} 吗?"):
            # 模拟卸载过程
            install_button.config(text="卸载中...", state="disabled")
            
            def simulate_uninstall():
                # 模拟卸载进度
                for i in range(1, 11):
                    install_button.config(text=f"卸载中... {i*10}%")
                    self.root.update()
                    time.sleep(0.1)
                
                # 删除应用目录
                if app.get('path') and os.path.exists(app['path']):
                    try:
                        shutil.rmtree(app['path'])
                    except Exception as e:
                        print(f"删除应用目录失败: {e}")
                
                # 卸载完成
                app['status'] = "not_installed"
                app['path'] = ""
                save_apps(self.apps)
                install_button.config(text="安装", bg="#4CAF50", fg="white", state="normal", command=lambda: self.install_app(index, app_list, install_button))
                
                # 显示卸载成功通知
                self.show_notification("应用商店", f"应用 {app['name']} 卸载成功!")
            
            # 在新线程中执行卸载过程
            threading.Thread(target=simulate_uninstall, daemon=True).start()
    
    def open_calculator(self):
        """打开计算器应用"""
        window_id, content = self.create_window("计算器", 400, 500)
        
        # 显示区域
        display = tk.Entry(content, font=("Arial", 20), justify="right", bd=5, relief="sunken")
        display.pack(fill="x", padx=10, pady=10)
        
        # 按钮框架
        button_frame = tk.Frame(content)
        button_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 按钮布局
        buttons = [
            ['7', '8', '9', '/'],
            ['4', '5', '6', '*'],
            ['1', '2', '3', '-'],
            ['0', '.', '=', '+']
        ]
        
        for i, row in enumerate(buttons):
            for j, button in enumerate(row):
                btn = tk.Button(button_frame, text=button, font=("Arial", 15), 
                               command=lambda b=button: self.calculator_button_click(b, display))
                btn.grid(row=i, column=j, sticky="nsew", padx=5, pady=5)
        
        # 清除按钮
        clear_btn = tk.Button(button_frame, text="C", font=("Arial", 15), 
                              command=lambda: display.delete(0, tk.END))
        clear_btn.grid(row=4, column=0, columnspan=4, sticky="nsew", padx=5, pady=5)
        
        # 调整网格大小
        for i in range(5):
            button_frame.grid_rowconfigure(i, weight=1)
        for j in range(4):
            button_frame.grid_columnconfigure(j, weight=1)
    
    def calculator_button_click(self, button, display):
        """计算器按钮点击处理"""
        if button == "=":
            try:
                result = eval(display.get())
                display.delete(0, tk.END)
                display.insert(tk.END, str(result))
            except Exception:
                display.delete(0, tk.END)
                display.insert(tk.END, "错误")
        else:
            display.insert(tk.END, button)
    
    def open_paint(self):
        """打开画图应用"""
        window_id, content = self.create_window("画图", 800, 600)
        
        # 画布
        self.canvas = tk.Canvas(content, bg="white", cursor="cross")
        self.canvas.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 工具栏
        toolbar = tk.Frame(content, bg="#f0f0f0")
        toolbar.pack(fill="x", padx=10, pady=5)
        
        # 画笔颜色
        self.pen_color = "black"
        color_frame = tk.Frame(toolbar, bg="#f0f0f0")
        color_frame.pack(side="left", padx=10)
        tk.Label(color_frame, text="颜色:", bg="#f0f0f0").pack(side="left")
        
        colors = ["black", "red", "blue", "green", "yellow", "purple"]
        for color in colors:
            btn = tk.Button(color_frame, width=3, bg=color, 
                           command=lambda c=color: setattr(self, 'pen_color', c))
            btn.pack(side="left", padx=2)
        
        # 画笔大小
        self.pen_size = 2
        size_frame = tk.Frame(toolbar, bg="#f0f0f0")
        size_frame.pack(side="left", padx=10)
        tk.Label(size_frame, text="大小:", bg="#f0f0f0").pack(side="left")
        
        sizes = [1, 2, 4, 6, 8, 10]
        for size in sizes:
            btn = tk.Button(size_frame, text=str(size), width=3, 
                           command=lambda s=size: setattr(self, 'pen_size', s))
            btn.pack(side="left", padx=2)
        
        # 清除按钮
        clear_btn = tk.Button(toolbar, text="清除", command=lambda: self.canvas.delete("all"))
        clear_btn.pack(side="right", padx=10)
        
        # 绑定鼠标事件
        self.canvas.bind("<Button-1>", self.start_drawing)
        self.canvas.bind("<B1-Motion>", self.draw)
    
    def start_drawing(self, event):
        """开始绘制"""
        self.last_x, self.last_y = event.x, event.y
    
    def draw(self, event):
        """绘制"""
        self.canvas.create_line(self.last_x, self.last_y, event.x, event.y, 
                               fill=self.pen_color, width=self.pen_size)
        self.last_x, self.last_y = event.x, event.y
    
    def open_music_player(self):
        """打开音乐播放器应用"""
        if has_pygame:
            pygame.mixer.init()
        
        window_id, content = self.create_window("音乐播放器", 600, 400)
        
        music_data = {"playlist": [], "current_index": -1, "is_playing": False, "window_id": window_id}
        
        top_frame = tk.Frame(content, bg="#2c3e50", height=40)
        top_frame.pack(fill="x")
        
        import_btn = tk.Button(top_frame, text="导入音乐", font=("Arial", 11), 
                               command=lambda: self.import_music(music_data))
        import_btn.pack(side="left", padx=10, pady=5)
        
        playlist_frame = tk.Frame(content, width=200, bg="#34495e")
        playlist_frame.pack(side="left", fill="y")
        
        tk.Label(playlist_frame, text="播放列表", font=("Arial", 12, "bold"), 
                 bg="#34495e", fg="white").pack(pady=10)
        
        playlist = tk.Listbox(playlist_frame, font=("Arial", 11), bg="#ecf0f1")
        playlist.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        def on_select(event):
            selection = event.widget.curselection()
            if selection:
                index = selection[0]
                music_data["current_index"] = index
                self.play_music(music_data, playlist)
        
        playlist.bind("<<ListboxSelect>>", on_select)
        music_data["playlist_widget"] = playlist
        
        player_frame = tk.Frame(content, bg="#f0f0f0")
        player_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        
        song_info = tk.Label(player_frame, text="未选择歌曲", font=("Arial", 14), bg="#f0f0f0")
        song_info.pack(pady=20)
        music_data["song_info"] = song_info
        
        music_data["progress"] = progress = tk.ttk.Progressbar(player_frame, length=400, mode="determinate")
        progress.pack(pady=20)
        
        control_frame = tk.Frame(player_frame, bg="#f0f0f0")
        control_frame.pack(pady=20)
        
        prev_btn = tk.Button(control_frame, text="⏮️", font=("Arial", 16), width=5,
                             command=lambda: self.prev_music(music_data, playlist))
        prev_btn.pack(side="left", padx=10)
        
        self.play_btn_ref = {"frame": control_frame, "music_data": music_data, "playlist": playlist}
        play_btn = tk.Button(control_frame, text="▶️", font=("Arial", 16), width=5,
                             command=lambda: self.toggle_play(music_data, playlist))
        play_btn.pack(side="left", padx=10)
        music_data["play_btn"] = play_btn
        
        next_btn = tk.Button(control_frame, text="⏭️", font=("Arial", 16), width=5,
                             command=lambda: self.next_music(music_data, playlist))
        next_btn.pack(side="left", padx=10)
    
    def import_music(self, music_data):
        """导入音乐文件"""
        file_paths = filedialog.askopenfilenames(
            filetypes=[("音频文件", "*.mp3 *.wav *.ogg *.flac"), ("所有文件", "*.*")]
        )
        if file_paths:
            playlist = music_data["playlist_widget"]
            for path in file_paths:
                filename = os.path.basename(path)
                playlist.insert(tk.END, filename)
                music_data["playlist"].append(path)
    
    def play_music(self, music_data, playlist_widget=None):
        """播放音乐"""
        if not playlist_widget:
            playlist_widget = music_data.get("playlist_widget")
        
        if music_data["current_index"] >= 0 and music_data["current_index"] < len(music_data["playlist"]):
            if has_pygame:
                pygame.mixer.music.load(music_data["playlist"][music_data["current_index"]].encode('utf-8'))
                pygame.mixer.music.play()
                music_data["is_playing"] = True
                music_data["song_info"].config(text=playlist_widget.get(music_data["current_index"]))
                music_data["play_btn"].config(text="⏸️")
            else:
                music_data["song_info"].config(text=playlist_widget.get(music_data["current_index"]) + " (模拟)")
                music_data["is_playing"] = True
        else:
            music_data["song_info"].config(text="未选择歌曲")
    
    def toggle_play(self, music_data, playlist_widget=None):
        """暂停/继续播放"""
        if not playlist_widget:
            playlist_widget = music_data.get("playlist_widget")
        
        if music_data["current_index"] < 0:
            return
        
        if has_pygame:
            if music_data["is_playing"]:
                pygame.mixer.music.pause()
                music_data["is_playing"] = False
                music_data["play_btn"].config(text="▶️")
            else:
                pygame.mixer.music.unpause()
                music_data["is_playing"] = True
                music_data["play_btn"].config(text="⏸️")
        else:
            music_data["is_playing"] = not music_data["is_playing"]
            status = "播放中" if music_data["is_playing"] else "已暂停"
            music_data["song_info"].config(text=f"{playlist_widget.get(music_data['current_index'])} ({status})")
    
    def prev_music(self, music_data, playlist_widget=None):
        """上一首"""
        if not playlist_widget:
            playlist_widget = music_data.get("playlist_widget")
        
        if len(music_data["playlist"]) > 0:
            music_data["current_index"] = (music_data["current_index"] - 1) % len(music_data["playlist"])
            playlist_widget.selection_clear(0, tk.END)
            playlist_widget.selection_set(music_data["current_index"])
            playlist_widget.activate(music_data["current_index"])
            self.play_music(music_data, playlist_widget)
    
    def next_music(self, music_data, playlist_widget=None):
        """下一首"""
        if not playlist_widget:
            playlist_widget = music_data.get("playlist_widget")
        
        if len(music_data["playlist"]) > 0:
            music_data["current_index"] = (music_data["current_index"] + 1) % len(music_data["playlist"])
            playlist_widget.selection_clear(0, tk.END)
            playlist_widget.selection_set(music_data["current_index"])
            playlist_widget.activate(music_data["current_index"])
            self.play_music(music_data, playlist_widget)
    
    def open_video_player(self):
        """打开视频播放器应用"""
        window_id, content = self.create_window("视频播放器", 800, 600)
        
        video_data = {"video_path": None, "is_playing": False, "window_id": window_id}
        
        top_frame = tk.Frame(content, bg="#2c3e50", height=40)
        top_frame.pack(fill="x")
        
        import_btn = tk.Button(top_frame, text="导入视频", font=("Arial", 11),
                                command=lambda: self.import_video(video_data, video_label))
        import_btn.pack(side="left", padx=10, pady=5)
        
        video_frame = tk.Frame(content, bg="black")
        video_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        video_label = tk.Label(video_frame, text="等待导入视频...", font=("Arial", 24),
                               bg="black", fg="white")
        video_label.pack(expand=True)
        video_data["label"] = video_label
        
        control_frame = tk.Frame(content, bg="#f0f0f0")
        control_frame.pack(fill="x", padx=10, pady=5)
        
        video_data["progress"] = progress = tk.ttk.Progressbar(control_frame, length=600, mode="determinate")
        progress.pack(side="left", padx=10)
        
        video_data["play_btn"] = play_btn = tk.Button(control_frame, text="▶️", font=("Arial", 12), width=5,
                                                       command=lambda: self.toggle_video_play(video_data))
        play_btn.pack(side="left", padx=10)
        
        video_data["pause_btn"] = pause_btn = tk.Button(control_frame, text="⏸️", font=("Arial", 12), width=5,
                                                          command=lambda: self.toggle_video_play(video_data))
        pause_btn.pack(side="left", padx=10)
    
    def import_video(self, video_data, label):
        """导入视频文件"""
        file_path = filedialog.askopenfilename(
            filetypes=[("视频文件", "*.mp4 *.avi *.mkv *.mov *.wmv"), ("所有文件", "*.*")]
        )
        if file_path:
            video_data["video_path"] = file_path
            video_data["is_playing"] = False
            filename = os.path.basename(file_path)
            label.config(text=f"已导入: {filename}\n点击播放按钮开始")
    
    def toggle_video_play(self, video_data):
        """播放/暂停视频"""
        if not video_data["video_path"]:
            messagebox.showwarning("提示", "请先导入视频文件")
            return
        
        video_data["is_playing"] = not video_data["is_playing"]
        if video_data["is_playing"]:
            video_data["play_btn"].config(text="⏸️")
            self.play_video(video_data)
        else:
            video_data["play_btn"].config(text="▶️")
    
    def play_video(self, video_data):
        """播放视频帧"""
        if not video_data["video_path"] or not video_data["is_playing"]:
            return
        
        try:
            import imageio
            video_data["reader"] = imageio.get_reader(video_data["video_path"])
            video_data["fps"] = video_data["reader"].get_meta_data().get('fps', 30)
            video_data["current_frame"] = 0
            
            def update_frame():
                if not video_data["is_playing"]:
                    return
                try:
                    frame = video_data["reader"].get_next_data()
                    frame_rgb = Image.fromarray(frame)
                    frame_tk = ImageTk.PhotoImage(frame_rgb.resize((640, 360)))
                    video_data["label"].config(image=frame_tk)
                    video_data["label"].image = frame_tk
                    video_data["current_frame"] += 1
                    
                    total_frames = video_data["reader"].get_meta_data().get('nframes', 1000)
                    if total_frames > 0:
                        progress_value = (video_data["current_frame"] / total_frames) * 100
                        video_data["progress"]["value"] = progress_value
                    
                    if video_data["is_playing"]:
                        delay = int(1000 / video_data["fps"])
                        video_data["label"].after(delay, lambda: self.play_video(video_data))
                except Exception:
                    video_data["is_playing"] = False
                    video_data["play_btn"].config(text="▶️")
            
            update_frame()
        except Exception as e:
            messagebox.showerror("错误", f"无法播放视频: {str(e)}\n请安装imageio: pip install imageio")
    
    def open_weather(self):
        """打开天气应用"""
        window_id, content = self.create_window("天气", 600, 400)
        
        # 城市选择
        city_frame = tk.Frame(content, bg="#f0f0f0")
        city_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(city_frame, text="城市:", bg="#f0f0f0", font=("Arial", 12)).pack(side="left", padx=10)
        city_var = tk.StringVar(value="北京")
        cities = ["北京", "上海", "广州", "深圳", "杭州"]
        city_menu = tk.OptionMenu(city_frame, city_var, *cities)
        city_menu.pack(side="left", padx=10)
        
        # 天气信息
        weather_frame = tk.Frame(content, bg="#f0f0f0")
        weather_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 当前天气
        current_frame = tk.Frame(weather_frame, bg="#f0f0f0")
        current_frame.pack(fill="x", pady=10)
        
        tk.Label(current_frame, text="当前天气", font=("Arial", 16, "bold"), bg="#f0f0f0").pack(pady=5)
        tk.Label(current_frame, text="☀️ 晴天", font=("Arial", 24), bg="#f0f0f0").pack(pady=5)
        tk.Label(current_frame, text="25°C", font=("Arial", 36, "bold"), bg="#f0f0f0").pack(pady=5)
        
        # 天气详情
        details_frame = tk.Frame(weather_frame, bg="#f0f0f0")
        details_frame.pack(fill="x", pady=10)
        
        details = ["湿度: 45%", "风速: 3m/s", "气压: 1013hPa"]
        for detail in details:
            tk.Label(details_frame, text=detail, font=("Arial", 12), bg="#f0f0f0").pack(pady=2)
    
    def shutdown(self):
        """关机功能，清理资源"""
        self.running = False
        
        # 清理资源
        try:
            # 清理通知
            for notification_id in [attr for attr in dir(self) if attr.startswith('notification_')]:
                if hasattr(self, notification_id):
                    notification = getattr(self, notification_id)
                    if hasattr(notification, 'winfo_exists') and notification.winfo_exists():
                        notification.destroy()
            
            # 清理窗口
            for window_id in list(self.windows.keys()):
                if window_id in self.windows:
                    window_info = self.windows[window_id]
                    if window_info['frame'].winfo_exists():
                        window_info['frame'].destroy()
                    if window_info['taskbar_btn'] and window_info['taskbar_btn'].winfo_exists():
                        window_info['taskbar_btn'].destroy()
            
            # 清理其他资源
            if hasattr(self, 'webview'):
                del self.webview
            
        except Exception as e:
            print(f"清理资源时出错: {e}")
        
        # 关机动画（在最顶层）
        shutdown_frame = tk.Frame(self.root, bg="#2d2d2d")
        shutdown_frame.place(x=0, y=0, relwidth=1, relheight=1)
        shutdown_frame.lift()  # 确保在最顶层
        
        shutdown_label = tk.Label(shutdown_frame, text="正在关机...", font=("Arial", 24), 
                                  bg="#2d2d2d", fg="white")
        shutdown_label.place(relx=0.5, rely=0.4, anchor="center")
        
        loading = tk.Label(shutdown_frame, text="", font=("Arial", 32), bg="#2d2d2d", fg="white")
        loading.place(relx=0.5, rely=0.6, anchor="center")
        
        def animate(i=0):
            if i < 10:
                try:
                    loading.config(text="◐◑◒◓"[i % 4])
                    self.root.after(500, animate, i+1)
                except:
                    pass
            else:
                try:
                    self.root.destroy()
                except:
                    pass
        
        animate()
    
    def __del__(self):
        """析构函数，确保资源被正确释放"""
        try:
            self.running = False
            # 清理其他资源
        except Exception as e:
            print(f"析构函数出错: {e}")

if __name__ == "__main__":
    try:
        root = tk.Tk()
        os_instance = SosoOS(root)
        root.mainloop()
    except Exception as e:
        print(f"错误: {str(e)}")