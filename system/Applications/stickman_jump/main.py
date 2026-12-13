# -*- coding: utf-8 -*-
"""
火柴人跳跃 —— Soso OS 应用包（.app）示例
空格 / ↑ / 鼠标点击 起跳，躲开迎面而来的方块，越跑越快。
最高分存在本应用目录的 best.txt 里。
"""
import math
import os
import random
import tkinter as tk

W, H = 660, 380
GROUND = 300
PLAYER_X = 120
PLAYER_H = 46
BG = "#fbfbfb"
INK = "#141414"
ACCENT = "#ff7a1a"
SOFT = "#b9b9b9"

BEST_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "best.txt")


def load_best():
    try:
        with open(BEST_FILE, "r", encoding="utf-8") as f:
            return int(f.read().strip() or 0)
    except Exception:
        return 0


def save_best(value):
    try:
        with open(BEST_FILE, "w", encoding="utf-8") as f:
            f.write(str(int(value)))
    except Exception:
        pass


def boxes_overlap(a, b):
    """两个矩形 (left, top, right, bottom) 是否相交"""
    return not (a[2] <= b[0] or a[0] >= b[2] or a[3] <= b[1] or a[1] >= b[3])


class Game:
    def __init__(self, root):
        self.root = root
        root.title("火柴人跳跃")
        root.configure(bg=BG)
        root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=W, height=H, bg=BG, highlightthickness=0)
        self.canvas.pack()

        self.best = load_best()

        self.canvas.bind("<Button-1>", self.jump)
        root.bind("<space>", self.jump)
        root.bind("<Up>", self.jump)
        root.bind("<r>", self.restart)
        root.bind("<R>", self.restart)
        root.bind("<Escape>", lambda event: root.destroy())

        self.clouds = [
            {"x": 40, "y": 60, "size": 1.0},
            {"x": 300, "y": 40, "size": 0.8},
            {"x": 520, "y": 90, "size": 1.2},
        ]
        self.reset()
        self.loop()

    # ---------- 状态 ----------
    def reset(self):
        self.player_y = float(GROUND - PLAYER_H)
        self.velocity = 0.0
        self.on_ground = True
        self.speed = 4.2
        self.score = 0
        self.dead = False
        self.phase = 0.0
        self.obstacles = []
        self.gap_left = 300.0
        self.distance = 0.0

    def restart(self, event=None):
        if self.dead:
            self.reset()

    def jump(self, event=None):
        if self.dead:
            self.reset()
            return
        if self.on_ground:
            self.velocity = -10.6
            self.on_ground = False

    # ---------- 主循环 ----------
    def loop(self):
        if not self.dead:
            self.step()
        self.render()
        self.root.after(16, self.loop)

    def step(self):
        self.phase += 0.22

        # 重力与落地
        self.velocity += 0.62
        self.player_y += self.velocity
        if self.player_y >= GROUND - PLAYER_H:
            self.player_y = float(GROUND - PLAYER_H)
            self.velocity = 0.0
            self.on_ground = True

        # 世界滚动
        self.distance += self.speed
        for cloud in self.clouds:
            cloud["x"] -= self.speed * 0.35 * cloud["size"]
            if cloud["x"] < -80:
                cloud["x"] = W + random.randint(20, 120)
                cloud["y"] = random.randint(30, 110)

        for obstacle in self.obstacles:
            obstacle["x"] -= self.speed

        passed = [obstacle for obstacle in self.obstacles if obstacle["x"] + obstacle["w"] < 0]
        for obstacle in passed:
            self.obstacles.remove(obstacle)
            self.score += 1
            self.speed = min(9.0, self.speed + 0.12)

        # 生成新障碍
        self.gap_left -= self.speed
        if self.gap_left <= 0:
            self.spawn()
            self.gap_left = random.randint(210, 330) - min(70, self.speed * 8)

        # 碰撞
        player_box = (PLAYER_X - 12, self.player_y + 4, PLAYER_X + 12, self.player_y + PLAYER_H)
        for obstacle in self.obstacles:
            box = (obstacle["x"], GROUND - obstacle["h"], obstacle["x"] + obstacle["w"], GROUND)
            if boxes_overlap(player_box, box):
                self.dead = True
                if self.score > self.best:
                    self.best = self.score
                    save_best(self.best)
                break

    def spawn(self):
        height = random.choice((26, 34, 42, 34))
        width = random.choice((18, 24))
        if height > 40:
            width = 18
        self.obstacles.append({"x": float(W + 10), "w": width, "h": height, "kind": random.choice(((0, 1), (0,), (1,)))})

    # ---------- 绘制 ----------
    def render(self):
        self.canvas.delete("all")

        for cloud in self.clouds:
            self.draw_cloud(cloud)

        # 地面
        self.canvas.create_rectangle(0, GROUND + 2, W, H, fill="#f7f7f7", outline="")
        self.canvas.create_line(0, GROUND + 1, W, GROUND + 1, fill=INK, width=2)
        offset = int(self.distance // 26) % 26
        for x in range(-26, W + 26, 26):
            self.canvas.create_line(x - offset, GROUND + 8, x - offset + 12, GROUND + 8, fill="#dcdcdc")

        for obstacle in self.obstacles:
            self.draw_obstacle(obstacle)

        self.draw_player()

        # 顶部信息
        self.canvas.create_text(22, 20, text="最佳 %d" % self.best, anchor="w", fill=SOFT, font=("Segoe UI", 11))
        self.canvas.create_text(W - 22, 20, text="%d" % self.score, anchor="e", fill=INK, font=("Segoe UI", 22, "bold"))

        if self.score == 0 and not self.dead and not self.obstacles:
            self.canvas.create_text(W / 2, 118, text="空格 / 点击 起跳，躲开方块",
                                    fill="#8a8a8a", font=("Segoe UI", 12))

        if self.dead:
            # 中间一张白卡片，比整屏点阵遮罩干净
            self.canvas.create_rectangle(W / 2 - 178, 96, W / 2 + 178, 244,
                                         fill="white", outline="#ececec", width=2)
            self.canvas.create_text(W / 2, 140, text="撞到了！", fill=ACCENT, font=("Segoe UI", 26, "bold"))
            self.canvas.create_text(W / 2, 186, text="分数 %d      最佳 %d" % (self.score, self.best),
                                    fill=INK, font=("Segoe UI", 14))
            self.canvas.create_text(W / 2, 220, text="空格 / 点击 再来一次", fill="#6f6f6f",
                                    font=("Segoe UI", 12))

    def draw_cloud(self, cloud):
        x, y, size = cloud["x"], cloud["y"], cloud["size"]
        for dx, dy, radius in ((0, 0, 16), (20, -8, 20), (44, 0, 15), (22, 8, 17)):
            r = radius * size
            self.canvas.create_oval(x + dx * size - r, y + dy * size - r * 0.7,
                                    x + dx * size + r, y + dy * size + r * 0.7,
                                    outline="", fill="#f1f1f1")

    def draw_obstacle(self, obstacle):
        left = obstacle["x"]
        top = GROUND - obstacle["h"]
        right = left + obstacle["w"]
        self.canvas.create_rectangle(left, top, right, GROUND, outline=ACCENT, fill=ACCENT, width=2)
        if obstacle["kind"] == (0, 1):
            # 带小眼睛的方块，撞上去更像"角色"
            cx = (left + right) / 2
            self.canvas.create_oval(cx - 6, top + 8, cx - 2, top + 12, fill="white", outline="")
            self.canvas.create_oval(cx + 2, top + 8, cx + 6, top + 12, fill="white", outline="")

    def draw_player(self):
        x = PLAYER_X
        top = self.player_y

        # 脚下的影子
        self.canvas.create_oval(x - 15, GROUND - 5, x + 15, GROUND + 3, fill="#e8e8e8", outline="")

        # 头（实心圆）
        head_cy = top + 9
        self.canvas.create_oval(x - 8, head_cy - 8, x + 8, head_cy + 8, fill=INK, outline=INK)
        # 身体
        shoulder = top + 18
        hip = top + 33
        self.canvas.create_line(x, shoulder, x, hip, fill=INK, width=3)

        if self.on_ground:
            swing = math.sin(self.phase) * 5
            # 手臂
            self.canvas.create_line(x, shoulder + 3, x - 12 - swing, shoulder + 11, fill=INK, width=3)
            self.canvas.create_line(x, shoulder + 3, x + 12 + swing, shoulder + 11, fill=INK, width=3)
            # 腿（跑步摆动）
            self.canvas.create_line(x, hip, x - 6 - swing, GROUND, fill=INK, width=3)
            self.canvas.create_line(x, hip, x + 6 + swing, GROUND, fill=INK, width=3)
        else:
            # 空中：手臂上举、腿收起
            self.canvas.create_line(x, shoulder + 2, x - 11, shoulder - 6, fill=INK, width=3)
            self.canvas.create_line(x, shoulder + 2, x + 11, shoulder - 6, fill=INK, width=3)
            self.canvas.create_line(x, hip, x - 8, hip + 9, fill=INK, width=3)
            self.canvas.create_line(x, hip, x + 7, hip + 11, fill=INK, width=3)


def main():
    root = tk.Tk()
    width, height = W, H
    screen_w = root.winfo_screenwidth()
    screen_h = root.winfo_screenheight()
    root.geometry("%dx%d+%d+%d" % (width, height, (screen_w - width) // 2, (screen_h - height) // 3))
    Game(root)
    root.mainloop()


if __name__ == "__main__":
    main()
