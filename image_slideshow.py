import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import glob
import time

class ImageSlideshowApp:
    def __init__(self, root):
        self.root = root
        self.root.title("图片循环播放器")
        self.root.geometry("800x600")
        self.root.minsize(600, 400)
        
        # 设置中文字体支持
        self.style = ttk.Style()
        self.style.configure("TLabel", font=("SimHei", 10))
        self.style.configure("TButton", font=("SimHei", 10))
        self.style.configure("TEntry", font=("SimHei", 10))
        
        # 状态变量
        self.images = []
        self.current_index = 0
        self.is_playing = False
        self.interval = 3  # 默认3秒
        self.last_update_time = 0
        self.image_label = None
        self.current_dir = os.getcwd()
        
        # 创建UI
        self.create_widgets()
        
        # 加载当前目录的图片
        self.load_images(self.current_dir)
        
        # 设置窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # 开始主循环更新
        self.update_slideshow()
    
    def create_widgets(self):
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 顶部：目录选择和显示
        dir_frame = ttk.Frame(main_frame, padding="5")
        dir_frame.pack(fill=tk.X)
        
        # 目录选择按钮
        self.dir_button = ttk.Button(dir_frame, text="选择目录", command=self.select_directory)
        self.dir_button.pack(side=tk.LEFT, padx=5)
        
        # 当前目录显示
        self.dir_label = ttk.Label(dir_frame, text=f"当前目录: {self.current_dir}")
        self.dir_label.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        # 中间：图片显示区域（占据大部分空间）
        self.display_frame = ttk.Frame(main_frame, relief=tk.SUNKEN)
        self.display_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # 初始图片标签
        self.image_label = ttk.Label(self.display_frame)
        self.image_label.pack(fill=tk.BOTH, expand=True)
        
        # 底部：控制按钮区域
        controls_frame = ttk.Frame(main_frame, padding="5")
        controls_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        # 左侧：保留为空或可用于其他信息
        # 右侧：所有控制按钮和间隔时间设置
        right_controls_frame = ttk.Frame(controls_frame)
        right_controls_frame.pack(side=tk.RIGHT, padx=5)
        
        # 播放控制按钮（位于右侧）
        button_frame = ttk.Frame(right_controls_frame)
        button_frame.pack(side=tk.LEFT, padx=10)
        
        # 播放/暂停按钮
        self.play_pause_button = ttk.Button(button_frame, text="播放", command=self.toggle_play_pause, width=10)
        self.play_pause_button.pack(side=tk.LEFT, padx=5)
        
        # 下一张按钮
        self.next_button = ttk.Button(button_frame, text="下一张", command=self.next_image, width=10)
        self.next_button.pack(side=tk.LEFT, padx=5)
        
        # 间隔时间设置（也位于右侧，在按钮旁边）
        interval_frame = ttk.Frame(right_controls_frame)
        interval_frame.pack(side=tk.LEFT, padx=10)
        
        ttk.Label(interval_frame, text="间隔时间(秒):").pack(side=tk.LEFT)
        
        vcmd = (self.root.register(self.validate_interval), '%P')
        self.interval_entry = ttk.Entry(interval_frame, width=5, validate="key", validatecommand=vcmd)
        self.interval_entry.insert(0, str(self.interval))
        self.interval_entry.pack(side=tk.LEFT, padx=5)
        
        # 应用按钮
        self.apply_button = ttk.Button(interval_frame, text="应用", command=self.apply_interval)
        self.apply_button.pack(side=tk.LEFT)
        
        # 底部：状态信息
        self.status_frame = ttk.Frame(main_frame, padding="5")
        self.status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = ttk.Label(self.status_frame, text="就绪")
        self.status_label.pack(side=tk.LEFT)
    
    def validate_interval(self, new_value):
        # 允许空值或大于0的数字
        if new_value == "":
            return True
        try:
            value = float(new_value)
            return value > 0
        except ValueError:
            return False
    
    def apply_interval(self):
        try:
            new_interval = float(self.interval_entry.get())
            if new_interval > 0:
                self.interval = new_interval
                self.status_label.config(text=f"间隔时间已设置为 {self.interval} 秒")
            else:
                messagebox.showerror("错误", "间隔时间必须大于0")
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")
    
    def select_directory(self):
        directory = filedialog.askdirectory(initialdir=self.current_dir)
        if directory:
            # 规范化路径，确保正确处理特殊字符
            self.current_dir = os.path.normpath(directory)
            self.dir_label.config(text=f"当前目录: {self.current_dir}")
            self.load_images(self.current_dir)
            self.current_index = 0
            self.status_label.config(text=f"已加载 {len(self.images)} 张图片")
            self.display_image()
    
    def load_images(self, directory):
        # 支持的图片格式
        image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp']
        self.images = []
        
        try:
            # 使用os.listdir替代glob，更好地处理包含特殊字符的路径
            for filename in os.listdir(directory):
                # 获取文件扩展名并转换为小写进行比较
                file_ext = os.path.splitext(filename)[1].lower()
                if file_ext in image_extensions:
                    # 构建完整路径并规范化
                    full_path = os.path.normpath(os.path.join(directory, filename))
                    self.images.append(full_path)
            
            # 排序图片列表
            self.images.sort()
            
        except Exception as e:
            self.status_label.config(text=f"加载图片时出错: {str(e)}")
            self.images = []
    
    def toggle_play_pause(self):
        self.is_playing = not self.is_playing
        if self.is_playing:
            self.play_pause_button.config(text="暂停")
            self.last_update_time = time.time()
        else:
            self.play_pause_button.config(text="播放")
    
    def next_image(self):
        if self.images:
            self.current_index = (self.current_index + 1) % len(self.images)
            self.display_image()
            self.last_update_time = time.time()
    
    def display_image(self):
        if not self.images:
            self.image_label.config(image="")
            self.image_label.config(text="当前目录中没有找到图片文件")
            return
        
        try:
            # 清空文字
            self.image_label.config(text="")
            
            # 加载图片
            image_path = self.images[self.current_index]
            image = Image.open(image_path)
            
            # 获取显示区域尺寸
            display_width = self.display_frame.winfo_width()
            display_height = self.display_frame.winfo_height()
            
            # 如果显示区域还没有实际尺寸，使用默认值
            if display_width < 100 or display_height < 100:
                display_width = 600
                display_height = 400
            
            # 计算图片缩放尺寸，保持宽高比
            img_ratio = image.width / image.height
            display_ratio = display_width / display_height
            
            if img_ratio > display_ratio:
                # 图片较宽，按宽度缩放
                new_width = display_width - 20  # 留出边距
                new_height = int(new_width / img_ratio)
            else:
                # 图片较高，按高度缩放
                new_height = display_height - 20  # 留出边距
                new_width = int(new_height * img_ratio)
            
            # 缩放图片
            resized_image = image.resize((new_width, new_height), Image.LANCZOS)
            
            # 转换为PhotoImage对象
            self.photo = ImageTk.PhotoImage(resized_image)
            
            # 显示图片
            self.image_label.config(image=self.photo)
            
            # 更新状态信息
            filename = os.path.basename(image_path)
            self.status_label.config(text=f"显示 {filename} ({self.current_index + 1}/{len(self.images)})")
            
        except Exception as e:
            self.image_label.config(image="")
            self.image_label.config(text=f"无法显示图片: {str(e)}")
            self.status_label.config(text=f"错误: {str(e)}")
    
    def update_slideshow(self):
        # 检查是否需要更新图片
        if self.is_playing and self.images:
            current_time = time.time()
            if current_time - self.last_update_time >= self.interval:
                self.next_image()
        
        # 继续循环更新
        self.root.after(100, self.update_slideshow)
    
    def on_closing(self):
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageSlideshowApp(root)
    root.mainloop()