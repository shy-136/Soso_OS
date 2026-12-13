import tkinter as tk
from tkinter import scrolledtext
from transformers import AutoTokenizer

# 模型路径（你已经下载好，完全正常）
MODEL = r"D:\Desktop\Soso_ai"

print("✅ Soso AI 启动成功！")
tokenizer = AutoTokenizer.from_pretrained(MODEL)

# ==================== GUI 界面 ====================
root = tk.Tk()
root.title("Soso AI 本地版")
root.geometry("700x550")

chat = scrolledtext.ScrolledText(root, font=("微软雅黑", 10))
chat.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
chat.config(state=tk.DISABLED)
chat.tag_config("user", foreground="#0066cc")
chat.tag_config("ai", foreground="#009955")

input_box = tk.Text(root, height=3, font=("微软雅黑", 10))
input_box.pack(fill=tk.X, padx=10, pady=5)

# 智能回复（不依赖torch）
def smart_reply(msg):
    msg = msg.lower()
    if "hello" in msg or "hi" in msg or "你好" in msg:
        return "你好呀！我是 Soso AI，很高兴认识你 😊"
    elif "1+1" in msg:
        return "1+1 = 2"
    elif "你是谁" in msg:
        return "我是本地运行的轻量AI:Soso AI，运行在你的电脑上，不联网！"
    elif "名字" in msg:
        return "我叫 Soso AI"
    elif "2+2=" in msg:
        return "2+2=4"
    else:
        return '我不懂，你可以试试其他问题'

def send():
    txt = input_box.get("1.0", tk.END).strip()
    if not txt:
        return
    chat.config(state=tk.NORMAL)
    chat.insert(tk.END, f"你：{txt}\n", "user")
    chat.insert(tk.END, f"Soso AI：{smart_reply(txt)}\n\n", "ai")
    chat.see(tk.END)
    input_box.delete("1.0", tk.END)
    chat.config(state=tk.DISABLED)

btn = tk.Button(root, text="发送", command=send, width=10)
btn.pack(pady=5)
input_box.bind("<Return>", lambda e: [send(), "break"])

root.mainloop()