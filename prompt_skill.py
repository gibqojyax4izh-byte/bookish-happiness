import tkinter as tk
from tkinter import messagebox
from deep_translator import GoogleTranslator
import requests, base64, io
from PIL import Image, ImageTk

# ===== 基础参数 =====
base_quality = "masterpiece, best quality"
style_map = {
    "动漫": "anime style",
    "写实": "realistic",
    "插画": "illustration"
}
camera = "full body, depth of field, cinematic composition"
lighting = "soft lighting, cinematic lighting"

negative = "low quality, blurry, bad hands, bad anatomy, extra fingers, worst quality"

# ===== 生成Prompt =====
def generate_prompt():
    chinese_input = input_text.get("1.0", tk.END).strip()

    if not chinese_input:
        messagebox.showwarning("提示", "请输入内容！")
        return

    try:
        english = GoogleTranslator(source='zh-CN', target='en').translate(chinese_input)

        quality_w = quality_scale.get()
        style_w = style_scale.get()
        light_w = light_scale.get()

        style = style_map.get(style_var.get(), "anime style")

        result = f"({base_quality}:{quality_w}), ({style}:{style_w}), {camera}, ({lighting}:{light_w}), {english}"

        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, result)

        negative_text.delete("1.0", tk.END)
        negative_text.insert(tk.END, negative)

    except Exception as e:
        messagebox.showerror("错误", str(e))

# ===== 复制 =====
def copy_prompt():
    root.clipboard_clear()
    root.clipboard_append(output_text.get("1.0", tk.END))
    messagebox.showinfo("提示", "已复制正向 Prompt！")

def copy_negative():
    root.clipboard_clear()
    root.clipboard_append(negative_text.get("1.0", tk.END))
    messagebox.showinfo("提示", "已复制负面 Prompt！")

# ===== 生成图片 =====
def generate_image():
    prompt = output_text.get("1.0", tk.END).strip()
    neg = negative_text.get("1.0", tk.END).strip()

    if not prompt:
        messagebox.showwarning("提示", "请先生成Prompt！")
        return

    try:
        url = "http://127.0.0.1:7860/sdapi/v1/txt2img"

        payload = {
            "prompt": prompt,
            "negative_prompt": neg,
            "steps": 20,
            "width": 512,
            "height": 768
        }

        res = requests.post(url, json=payload)
        result = res.json()

        image_data = base64.b64decode(result['images'][0])
        image = Image.open(io.BytesIO(image_data))

        # ===== 修复显示问题 =====
        image_label.config(image='')

        image = image.resize((300, 450))
        img_tk = ImageTk.PhotoImage(image)

        image_label.config(image=img_tk)
        image_label.image = img_tk
        image_label.update()

    except Exception as e:
        messagebox.showerror("错误", str(e))

# ===== GUI =====
root = tk.Tk()
root.title("AI绘图Prompt生成器（完整版）")
root.geometry("750x700")

# 输入
tk.Label(root, text="输入中文描述：").pack()
input_text = tk.Text(root, height=4)
input_text.pack(fill="x")

# 风格选择
style_var = tk.StringVar(value="动漫")
tk.Label(root, text="风格：").pack()
for s in ["动漫", "写实", "插画"]:
    tk.Radiobutton(root, text=s, variable=style_var, value=s).pack(anchor="w")

# 权重控制
tk.Label(root, text="权重控制").pack()

tk.Label(root, text="质量").pack()
quality_scale = tk.Scale(root, from_=0.5, to=2.0, resolution=0.1, orient="horizontal")
quality_scale.set(1.2)
quality_scale.pack(fill="x")

tk.Label(root, text="风格权重").pack()
style_scale = tk.Scale(root, from_=0.5, to=2.0, resolution=0.1, orient="horizontal")
style_scale.set(1.0)
style_scale.pack(fill="x")

tk.Label(root, text="光影权重").pack()
light_scale = tk.Scale(root, from_=0.5, to=2.0, resolution=0.1, orient="horizontal")
light_scale.set(1.0)
light_scale.pack(fill="x")

# 按钮
tk.Button(root, text="生成Prompt", command=generate_prompt).pack(pady=5)
tk.Button(root, text="生成图片", command=generate_image).pack(pady=5)

# 输出
tk.Label(root, text="正向 Prompt：").pack()
output_text = tk.Text(root, height=6)
output_text.pack(fill="both")

tk.Label(root, text="负面 Prompt：").pack()
negative_text = tk.Text(root, height=4)
negative_text.pack(fill="both")

# 复制按钮
btn_frame = tk.Frame(root)
btn_frame.pack()

tk.Button(btn_frame, text="复制正向", command=copy_prompt).pack(side="left", padx=5)
tk.Button(btn_frame, text="复制负向", command=copy_negative).pack(side="left", padx=5)

# 图片显示
tk.Label(root, text="生成结果：").pack()
image_label = tk.Label(root)
image_label.pack()

root.mainloop()