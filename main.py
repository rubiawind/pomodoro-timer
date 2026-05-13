import tkinter as tk
from tkinter import messagebox
import time
import threading
import winsound


WORK_MIN = 25
BREAK_MIN = 5
LONG_BREAK_MIN = 15
POMOS_BEFORE_LONG_BREAK = 4


class PomodoroTimer:
    def __init__(self, root):
        self.root = root
        self.root.title("🍅 番茄钟")
        self.root.geometry("400x500")
        self.root.resizable(False, False)

        self.remaining = 0
        self.running = False
        self.paused = False
        self.mode = "work"  # work / break / long_break
        self.pomo_count = 0
        self.timer_thread = None

        self._setup_ui()
        self._reset_timer()

    def _setup_ui(self):
        # 模式标签
        self.mode_label = tk.Label(self.root, text="工作时间", font=("Arial", 18))
        self.mode_label.pack(pady=(30, 10))

        # 番茄计数
        self.count_label = tk.Label(self.root, text="🍅 0", font=("Arial", 14))
        self.count_label.pack()

        # 时间显示
        self.time_label = tk.Label(self.root, text="25:00", font=("Arial", 64, "bold"))
        self.time_label.pack(pady=20)

        # 按钮区域
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=20)

        self.start_btn = tk.Button(btn_frame, text="开始", width=8, height=2,
                                   command=self.start, bg="#4CAF50", fg="white")
        self.start_btn.grid(row=0, column=0, padx=5)

        self.pause_btn = tk.Button(btn_frame, text="暂停", width=8, height=2,
                                   command=self.pause, bg="#FF9800", fg="white", state="disabled")
        self.pause_btn.grid(row=0, column=1, padx=5)

        self.reset_btn = tk.Button(btn_frame, text="重置", width=8, height=2,
                                   command=self.reset, bg="#f44336", fg="white")
        self.reset_btn.grid(row=0, column=2, padx=5)

        # 进度条 (简单的 Label 模拟)
        self.progress = tk.Canvas(self.root, width=350, height=20, bg="#e0e0e0", highlightthickness=0)
        self.progress.pack(pady=30)
        self.progress_bar = self.progress.create_rectangle(0, 0, 0, 20, fill="#4CAF50", width=0)

        # 总时长
        self.total_seconds = WORK_MIN * 60

    def _reset_timer(self):
        self.running = False
        self.paused = False
        self.mode = "work"
        self.total_seconds = WORK_MIN * 60
        self.remaining = self.total_seconds
        self._update_display()
        self._update_mode_label()
        self.start_btn.config(state="normal", text="开始")
        self.pause_btn.config(state="disabled", text="暂停")
        self._update_progress()

    def _update_display(self):
        mins, secs = divmod(self.remaining, 60)
        self.time_label.config(text=f"{mins:02d}:{secs:02d}")

    def _update_mode_label(self):
        if self.mode == "work":
            self.mode_label.config(text="工作时间 💪")
            self.progress.itemconfig(self.progress_bar, fill="#4CAF50")
        elif self.mode == "break":
            self.mode_label.config(text="休息时间 ☕")
            self.progress.itemconfig(self.progress_bar, fill="#2196F3")
        else:
            self.mode_label.config(text="长休息时间 🎉")
            self.progress.itemconfig(self.progress_bar, fill="#9C27B0")

    def _update_progress(self):
        if self.total_seconds > 0:
            pct = max(0, self.remaining / self.total_seconds)
            self.progress.coords(self.progress_bar, 0, 0, 350 * (1 - pct), 20)

    def _beep(self):
        try:
            winsound.Beep(880, 500)
            winsound.Beep(1100, 500)
        except Exception:
            print("\a")

    def _switch_mode(self):
        if self.mode == "work":
            self.pomo_count += 1
            self.count_label.config(text=f"🍅 {self.pomo_count}")
            if self.pomo_count % POMOS_BEFORE_LONG_BREAK == 0:
                self.mode = "long_break"
                self.total_seconds = LONG_BREAK_MIN * 60
            else:
                self.mode = "break"
                self.total_seconds = BREAK_MIN * 60
        else:
            self.mode = "work"
            self.total_seconds = WORK_MIN * 60

        self.remaining = self.total_seconds
        self._update_mode_label()
        self._update_display()
        self._update_progress()

    def _countdown(self):
        while self.remaining > 0 and self.running:
            if self.paused:
                time.sleep(0.5)
                continue
            time.sleep(1)
            self.remaining -= 1
            self.root.after(0, self._update_display)
            self.root.after(0, self._update_progress)

        if self.running and self.remaining <= 0:
            self.running = False
            self.root.after(0, self._beep)
            self.root.after(0, self._on_timer_done)

    def _on_timer_done(self):
        msg = "时间到！休息一下吧 ☕" if self.mode == "work" else "休息结束，继续加油 💪"
        messagebox.showinfo("番茄钟", msg)
        self._switch_mode()
        self.start_btn.config(text="开始")
        self.pause_btn.config(state="disabled", text="暂停")
        self.start_btn.config(state="normal")

    def start(self):
        if self.running:
            return
        self.running = True
        self.start_btn.config(state="disabled")
        self.pause_btn.config(state="normal", text="暂停")
        self.timer_thread = threading.Thread(target=self._countdown, daemon=True)
        self.timer_thread.start()

    def pause(self):
        if not self.running:
            return
        self.paused = not self.paused
        self.pause_btn.config(text="继续" if self.paused else "暂停")

    def reset(self):
        self.running = False
        self.paused = False
        time.sleep(0.2)  # 等待线程退出
        self._reset_timer()


if __name__ == "__main__":
    root = tk.Tk()
    app = PomodoroTimer(root)
    root.mainloop()
