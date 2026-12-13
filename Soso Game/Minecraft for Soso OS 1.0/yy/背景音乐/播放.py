import os
import pygame
import threading
import time

# 确保pygame mixer正确初始化
def init_pygame_mixer():
    # 尝试不同的初始化参数
    try:
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        return True
    except:
        try:
            pygame.mixer.init()
            return True
        except:
            return False

def play_music():
    if not init_pygame_mixer():
        print("无法初始化音频设备，音乐将无法播放")
        return
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    ogg_files = [f for f in os.listdir(script_dir) if f.lower().endswith('.ogg')]
    print(f"找到 {len(ogg_files)} 个.ogg文件:")
    for f in ogg_files:
        print(f"  - {f}")
    
    for filename in ogg_files:
        filepath = os.path.join(script_dir, filename)
        print(f"\n正在播放: {filename}")
        try:
            pygame.mixer.music.load(filepath)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
            print(f"播放完成: {filename}")
        except Exception as e:
            print(f"播放 {filename} 时出错: {e}")
    
    print("\n所有文件播放完毕！")

# 后台播放音乐
print("音乐已开始播放，游戏将继续启动...")
music_thread = threading.Thread(target=play_music)
music_thread.daemon = True  # 设置为守护线程，主程序退出时自动结束
music_thread.start()

# 给音乐初始化一点时间
time.sleep(1)
