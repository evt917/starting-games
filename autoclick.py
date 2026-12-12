import threading
import time
import tkinter as tk
from tkinter import ttk
import pyautogui
import random

try:
    import keyboard
except ImportError:
    keyboard = None


class AutoClicker:
    def __init__(self):
        self.running = False
        self.thread = None
        self.max_cps = 20

    def start(self, interval_ms, random_offset_ms, button,
              repeat_mode, repeat_count, use_current_pos, pos_x, pos_y,
              use_random_offset=False):
        if self.running:
            return
        self.running = True

        def run():
            clicks_done = 0
            while self.running:
                if use_current_pos:
                    x, y = pyautogui.position()
                else:
                    x, y = pos_x, pos_y

                actual_interval = interval_ms
                if use_random_offset and random_offset_ms > 0:
                    offset = random.randint(-random_offset_ms, random_offset_ms)
                    actual_interval = interval_ms + offset

                pyautogui.click(x=x, y=y, button=button.lower())
                clicks_done += 1
                if repeat_mode == "fixed" and clicks_done >= repeat_count:
                    break
                time.sleep(max(0, actual_interval / 1000))
            self.running = False

        self.thread = threading.Thread(target=run, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False


class AutoClickerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Autoclicker")
        self.root.geometry("740x640")
        self.root.attributes('-topmost', True)
        try:
            self.root.minsize(600, 560)
        except Exception:
            pass
        self.clicker = AutoClicker()

        frame_cap = ttk.LabelFrame(root, text="Max CPS Cap")
        frame_cap.grid(row=0, column=0, padx=10, pady=5, sticky="ew")
        self.cps_var = tk.IntVar(value=20)
        ttk.Entry(frame_cap, width=6, textvariable=self.cps_var).grid(row=0, column=0)
        ttk.Button(frame_cap, text="Apply", command=self.apply_cap).grid(row=0, column=1)

        frame_interval = ttk.LabelFrame(root, text="Click interval")
        frame_interval.grid(row=1, column=0, padx=10, pady=5, sticky="ew")
        self.hours_var = tk.IntVar(value=0)
        self.mins_var = tk.IntVar(value=0)
        self.secs_var = tk.IntVar(value=0)
        self.ms_var = tk.IntVar(value=100)
        ttk.Entry(frame_interval, width=5, textvariable=self.hours_var).grid(row=0, column=0)
        ttk.Entry(frame_interval, width=5, textvariable=self.mins_var).grid(row=0, column=1)
        ttk.Entry(frame_interval, width=5, textvariable=self.secs_var).grid(row=0, column=2)
        ttk.Entry(frame_interval, width=8, textvariable=self.ms_var).grid(row=0, column=3)
        self.use_random_offset_var = tk.BooleanVar(value=False)
        self.random_offset_var = tk.IntVar(value=40)
        ttk.Checkbutton(frame_interval, text="Random offset ± ms",
                        variable=self.use_random_offset_var).grid(row=1, column=0, sticky="w", columnspan=2)
        self.random_offset_entry = ttk.Entry(frame_interval, width=10, textvariable=self.random_offset_var)
        self.random_offset_entry.grid(row=1, column=2, sticky="w")
        self.use_random_offset_var.trace_add('write', lambda *args: self.update_random_offset_state())
        self.update_random_offset_state()

        frame_options = ttk.LabelFrame(root, text="Click options")
        frame_options.grid(row=2, column=0, padx=10, pady=5, sticky="ew")
        self.button_var = tk.StringVar(value="Left")
        ttk.Label(frame_options, text="Button:").grid(row=0, column=0, padx=(4,2))
        ttk.Combobox(frame_options, textvariable=self.button_var,
                 values=["Left", "Right"], width=12, state="readonly").grid(row=0, column=1)

        frame_repeat = ttk.LabelFrame(root, text="Click repeat")
        frame_repeat.grid(row=3, column=0, padx=10, pady=5, sticky="ew")
        self.repeat_mode_var = tk.StringVar(value="until")
        self.repeat_count_var = tk.IntVar(value=1)
        ttk.Radiobutton(frame_repeat, text="Repeat", variable=self.repeat_mode_var,
                        value="fixed").grid(row=0, column=0)
        ttk.Entry(frame_repeat, width=5, textvariable=self.repeat_count_var).grid(row=0, column=1)
        ttk.Radiobutton(frame_repeat, text="Repeat until stopped",
                        variable=self.repeat_mode_var, value="until").grid(row=1, column=0, columnspan=2)

        frame_cursor = ttk.LabelFrame(root, text="Cursor position")
        frame_cursor.grid(row=4, column=0, padx=10, pady=5, sticky="ew")
        self.use_current_pos_var = tk.BooleanVar(value=True)
        ttk.Radiobutton(frame_cursor, text="Current location",
                        variable=self.use_current_pos_var, value=True).grid(row=0, column=0, sticky="w")
        ttk.Radiobutton(frame_cursor, text="Pick location",
                        variable=self.use_current_pos_var, value=False).grid(row=0, column=1, sticky="w")
        self.pos_x_var = tk.IntVar(value=0)
        self.pos_y_var = tk.IntVar(value=0)
        ttk.Label(frame_cursor, text="X:").grid(row=1, column=0, sticky="e", padx=(4,2))
        self.pos_x_entry = ttk.Entry(frame_cursor, width=10, textvariable=self.pos_x_var)
        self.pos_x_entry.grid(row=1, column=1, sticky="w")
        ttk.Label(frame_cursor, text="Y:").grid(row=1, column=2, sticky="e", padx=(8,2))
        self.pos_y_entry = ttk.Entry(frame_cursor, width=10, textvariable=self.pos_y_var)
        self.pos_y_entry.grid(row=1, column=3, sticky="w")
        ttk.Button(frame_cursor, text="Set current", command=self.set_pos_to_current).grid(row=2, column=1, columnspan=2, pady=6)
        # Keep coordinate inputs enabled/disabled based on selection
        try:
            self.use_current_pos_var.trace('w', lambda *a: self.update_cursor_inputs())
        except Exception:
            pass
        self.update_cursor_inputs()

        frame_controls = ttk.Frame(root)
        frame_controls.grid(row=5, column=0, padx=10, pady=10, sticky="ew")
        ttk.Button(frame_controls, text="Start", command=self.start_clicking).grid(row=0, column=0)
        ttk.Button(frame_controls, text="Stop", command=self.stop_clicking).grid(row=0, column=1)

    def apply_cap(self):
        v = self.cps_var.get()
        if v < 1:
            v = 1
        self.clicker.max_cps = v

    def compute_interval_ms(self):
        return ((self.hours_var.get() * 3600 +
                 self.mins_var.get() * 60 +
                 self.secs_var.get()) * 1000 +
                self.ms_var.get())

    def set_pos_to_current(self):
        try:
            x, y = pyautogui.position()
            self.pos_x_var.set(int(x))
            self.pos_y_var.set(int(y))
        except Exception:
            pass

    def update_cursor_inputs(self):
        use_current = self.use_current_pos_var.get()
        state = 'disabled' if use_current else 'normal'
        try:
            self.pos_x_entry.configure(state=state)
            self.pos_y_entry.configure(state=state)
        except Exception:
            pass

    def update_random_offset_state(self):
        enabled = self.use_random_offset_var.get()
        state = 'normal' if enabled else 'disabled'
        try:
            self.random_offset_entry.configure(state=state)
        except Exception:
            pass

    def start_clicking(self):
        interval_ms = self.compute_interval_ms()
        random_offset_ms = max(0, self.random_offset_var.get())
        button = self.button_var.get()
        repeat_mode = "until" if self.repeat_mode_var.get() == "until" else "fixed"
        repeat_count = max(1, self.repeat_count_var.get())
        use_current_pos = self.use_current_pos_var.get()
        pos_x = self.pos_x_var.get()
        pos_y = self.pos_y_var.get()
        self.clicker.start(interval_ms, random_offset_ms, button,
                           repeat_mode, repeat_count, use_current_pos, pos_x, pos_y,
                           self.use_random_offset_var.get())

    def stop_clicking(self):
        self.clicker.stop()

    def toggle_hotkey(self):
        if self.clicker.running:
            self.stop_clicking()
        else:
            self.start_clicking()

    def setup_global_hotkey(self):
        if keyboard is None:
            return
        keyboard.add_hotkey('s', self.toggle_hotkey, trigger_on_release=False, suppress=False)


root = tk.Tk()
app = AutoClickerGUI(root)
app.setup_global_hotkey()
root.mainloop()
