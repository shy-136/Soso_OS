import random
from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import os
import subprocess

# 先创建Ursina应用实例
app = Ursina()

# 然后再加载纹理
grass_texture = load_texture('assets/grass_block.png')
stone_texture = load_texture('assets/stone_block.png')
brick_texture = load_texture('assets/brick_block.png')
dirt_texture = load_texture('assets/dirt_block.png')

block_pick = 0

def update():
    global block_pick
    if held_keys['1']:
        block_pick = 0
    if held_keys['2']:
        block_pick = 1
    if held_keys['3']:
        block_pick = 2
    if held_keys['4']:
        block_pick = 3

class block(Button):
    def __init__(self, position=(0,0,0), texture=grass_texture):
        super().__init__(
            parent = scene,
            position = position,
            model = 'assets/block',
            origin_y = 0.5,
            texture = texture,
            scale = 0.5,
            color = color.white
        )
    
    def input(self, key):
        if self.hovered:
            if key == 'left mouse down':
                destroy(self)
            if key == 'right mouse down':
                if block_pick == 0:
                    block(position=self.position+mouse.normal, texture=grass_texture)
                if block_pick == 1:
                    block(position=self.position+mouse.normal, texture=stone_texture)
                if block_pick == 2:
                    block(position=self.position+mouse.normal, texture=brick_texture)
                if block_pick == 3:
                    block(position=self.position+mouse.normal, texture=dirt_texture)

for z in range(40):
    for x in range(40):
        block(position=(x, 0, z))

player = FirstPersonController()

# 播放背景音乐（在游戏启动前，后台运行）
print("正在启动背景音乐...")
subprocess.Popen(["python", "yy\背景音乐\播放.py"], shell=True)

app.run()