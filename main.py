import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import pyautogui
import keyboard

# 安全设置：移动到屏幕角落可强制停止
pyautogui.FAILSAFE = True


class 鼠标连点器:
    def __init__(self):
        self.窗口 = tk.Tk()
        self.窗口.title("鼠标连点器")
        self.窗口.geometry("360x340")
        self.窗口.resizable(False, False)

        self.运行中 = False
        self.线程 = None

        self._创建界面()
        self._绑定事件()
        self.窗口.mainloop()

    def _创建界面(self):
        # ---- 标题 ----
        ttk.Label(self.窗口, text="鼠标连点器", font=("微软雅黑", 16, "bold")).pack(pady=(15, 10))

        # ---- 点击间隔 ----
        间隔框 = ttk.Frame(self.窗口)
        间隔框.pack(pady=5)
        ttk.Label(间隔框, text="点击间隔（秒）：", font=("微软雅黑", 10)).pack(side=tk.LEFT)
        self.间隔变量 = tk.StringVar(value="0.05")
        self.间隔输入 = ttk.Entry(间隔框, textvariable=self.间隔变量, width=8, font=("微软雅黑", 10))
        self.间隔输入.pack(side=tk.LEFT, padx=5)

        # ---- 鼠标按钮 ----
        按钮框 = ttk.Frame(self.窗口)
        按钮框.pack(pady=5)
        ttk.Label(按钮框, text="鼠标按钮：", font=("微软雅黑", 10)).pack(side=tk.LEFT)
        self.按钮选择 = ttk.Combobox(按钮框, values=["左键", "右键", "中键"], state="readonly", width=6, font=("微软雅黑", 10))
        self.按钮选择.current(0)
        self.按钮选择.pack(side=tk.LEFT, padx=5)

        # ---- 点击次数 ----
        次数框 = ttk.Frame(self.窗口)
        次数框.pack(pady=5)
        ttk.Label(次数框, text="点击次数：", font=("微软雅黑", 10)).pack(side=tk.LEFT)
        self.次数变量 = tk.StringVar(value="0")
        self.次数输入 = ttk.Entry(次数框, textvariable=self.次数变量, width=8, font=("微软雅黑", 10))
        self.次数输入.pack(side=tk.LEFT, padx=5)
        ttk.Label(次数框, text="（0 = 无限）", font=("微软雅黑", 9)).pack(side=tk.LEFT)

        # ---- 热键 ----
        热键框 = ttk.Frame(self.窗口)
        热键框.pack(pady=5)
        ttk.Label(热键框, text="启动/停止热键：F6", font=("微软雅黑", 10), foreground="gray").pack()

        # ---- 开始/停止按钮 ----
        按钮行 = ttk.Frame(self.窗口)
        按钮行.pack(pady=10)
        self.开始按钮 = ttk.Button(按钮行, text="开始（F6）", command=self._切换状态, width=14)
        self.开始按钮.pack(side=tk.LEFT, padx=5)
        self.停止按钮 = ttk.Button(按钮行, text="停止（F6）", command=self._停止, state=tk.DISABLED, width=14)
        self.停止按钮.pack(side=tk.LEFT, padx=5)

        # ---- 状态显示 ----
        self.状态标签 = ttk.Label(self.窗口, text="● 已停止", font=("微软雅黑", 11), foreground="red")
        self.状态标签.pack(pady=10)

        # ---- 使用说明 ----
        说明框 = ttk.LabelFrame(self.窗口, text="使用说明", padding=8)
        说明框.pack(pady=5, padx=15, fill=tk.X)
        说明文字 = "1. 设置点击间隔（推荐 0.05 秒）\n2. 选择鼠标按钮（左键/右键/中键）\n3. 设置点击次数（0 表示无限点击）\n4. 按 F6 或点击按钮开始/停止\n\n⚠ 将鼠标移到屏幕左上角可紧急停止"
        ttk.Label(说明框, text=说明文字, font=("微软雅黑", 9), justify=tk.LEFT).pack()

    def _绑定事件(self):
        self.窗口.protocol("WM_DELETE_WINDOW", self._关闭窗口)
        keyboard.add_hotkey("f6", self._切换状态)

    def _切换状态(self):
        if self.运行中:
            self._停止()
        else:
            self._开始()

    def _开始(self):
        try:
            self.间隔秒数 = float(self.间隔变量.get())
            if self.间隔秒数 < 0.01:
                messagebox.showwarning("警告", "间隔不能小于 0.01 秒")
                return
        except ValueError:
            messagebox.showwarning("警告", "请输入有效的间隔时间")
            return

        try:
            self.总次数 = int(self.次数变量.get())
            if self.总次数 < 0:
                messagebox.showwarning("警告", "点击次数不能为负数")
                return
        except ValueError:
            messagebox.showwarning("警告", "请输入有效的点击次数")
            return

        self.运行中 = True
        self.开始按钮.config(state=tk.DISABLED)
        self.停止按钮.config(state=tk.NORMAL)
        self.状态标签.config(text="● 运行中...（3秒后开始）", foreground="orange")
        self.间隔输入.config(state=tk.DISABLED)
        self.按钮选择.config(state=tk.DISABLED)
        self.次数输入.config(state=tk.DISABLED)

        self.线程 = threading.Thread(target=self._连点循环, daemon=True)
        self.线程.start()

    def _连点循环(self):
        time.sleep(3)  # 3秒准备时间

        按钮映射 = {"左键": "left", "右键": "right", "中键": "middle"}
        按钮类型 = 按钮映射[self.按钮选择.get()]

        已点击 = 0
        while self.运行中:
            pyautogui.click(button=按钮类型)
            已点击 += 1

            if self.总次数 > 0 and 已点击 >= self.总次数:
                break

            time.sleep(self.间隔秒数)

        if self.运行中:
            self.窗口.after(0, self._停止)

    def _停止(self):
        self.运行中 = False
        self.开始按钮.config(state=tk.NORMAL)
        self.停止按钮.config(state=tk.DISABLED)
        self.状态标签.config(text="● 已停止", foreground="red")
        self.间隔输入.config(state=tk.NORMAL)
        self.按钮选择.config(state="readonly")
        self.次数输入.config(state=tk.NORMAL)

    def _关闭窗口(self):
        self.运行中 = False
        keyboard.unhook_all()
        self.窗口.destroy()


if __name__ == "__main__":
    鼠标连点器()
