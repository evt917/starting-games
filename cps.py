import tkinter as tk
from tkinter import ttk
import time
import statistics
import random

class CPSTester:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("CPS Tester")
        self.root.geometry("620x560")
        self.root.configure(bg="#111214")

        self.tabs_order = ["2s", "10s", "Infinite"]
        self.mode_seconds = {"2s": 2, "10s": 10, "Infinite": -1}

        self.tab_states = {}
        for name in self.tabs_order:
            self.tab_states[name] = {
                "clicks": 0,
                "running": False,
                "paused": False,
                "start_time": 0.0,
                "pause_time": 0.0,
                "total_time": 0.0,
                "all_cps": [],
                "last_overall_update": 0.0
            }

        self.header = tk.Label(self.root, text="CPS Tester", fg="white", bg="#111214", font=("Segoe UI", 26))
        self.header.pack(pady=10)

        self.style = ttk.Style()
        self.style.theme_use("default")
        self.style.configure("TNotebook", background="#111214", borderwidth=0)
        self.style.configure("TNotebook.Tab", background="#1f1f1f", foreground="white", padding=[18, 10])
        self.style.map("TNotebook.Tab", background=[("selected", "#2b2b2b")])

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill="both", padx=12, pady=6)
        self.frames = {}
        for name in self.tabs_order:
            f = tk.Frame(self.notebook, bg="#111214")
            self.frames[name] = f
            self.notebook.add(f, text=name)

        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)

        self.stats_label = tk.Label(
            self.root,
            text="Clicks: 0 | Time: 0.00 | CPS: 0.00",
            fg="white",
            bg="#111214",
            font=("Segoe UI", 15)
        )
        self.stats_label.pack(pady=8)

        self.percentile_label = tk.Label(self.root, text="", fg="#00d4ff", bg="#111214", font=("Segoe UI", 14))
        self.percentile_label.pack(pady=4)

        self.big_button = tk.Button(
            self.root,
            text="CLICK",
            font=("Segoe UI", 30),
            width=14,
            height=2,
            bg="#1f6feb",
            fg="white",
            activebackground="#1a5fd6",
            command=self.big_button_click
        )
        self.big_button.pack(pady=18)

        self.controls_frame = tk.Frame(self.root, bg="#111214")
        self.controls_frame.pack(pady=6)

        self.pause_button = tk.Button(
            self.controls_frame,
            text="Pause",
            font=("Segoe UI", 13),
            width=10,
            bg="#333",
            fg="white",
            activebackground="#444",
            command=self.toggle_pause
        )
        self.pause_button.grid(row=0, column=0, padx=6)

        self.reset_button = tk.Button(
            self.controls_frame,
            text="Reset Tab",
            font=("Segoe UI", 13),
            width=10,
            bg="#333",
            fg="white",
            activebackground="#444",
            command=self.reset_current_tab
        )
        self.reset_button.grid(row=0, column=1, padx=6)
        self.reset_button.grid_remove()

        self.reset_all_button = tk.Button(
            self.controls_frame,
            text="Reset All",
            font=("Segoe UI", 13),
            width=10,
            bg="#333",
            fg="white",
            activebackground="#444",
            command=self.reset_all_tabs
        )
        self.reset_all_button.grid(row=0, column=2, padx=6)

        self.footer = tk.Label(
            self.root,
            text="Total Time: 0.0s | Overall Avg CPS: 0.00",
            fg="white",
            bg="#111214",
            font=("Segoe UI", 13)
        )
        self.footer.pack(pady=10)

        self.root.bind("<space>", self.space_press)
        self.last_overall_tick = time.time()
        self.update_loop()
        self.root.mainloop()

    def current_tab_name(self):
        return self.notebook.tab(self.notebook.select(), "text")

    def on_tab_change(self, event=None):
        name = self.current_tab_name()
        self.update_ui_from_state(name)

    def update_ui_from_state(self, name):
        s = self.tab_states[name]

        if s["running"]:
            if s["paused"]:
                elapsed = max(0.0, s["pause_time"] - s["start_time"])
            else:
                elapsed = max(0.0, time.time() - s["start_time"])
        else:
            elapsed = 0.0

        cps = (s["clicks"] / elapsed) if elapsed > 0 else 0.0

        self.stats_label.config(
            text=f"Clicks: {s['clicks']} | Time: {elapsed:.2f} | CPS: {cps:.2f}"
        )

        if not s["running"] and len(s["all_cps"]) > 0:
            last = s["all_cps"][-1]
            p = self.percentile(last)
            self.percentile_label.config(text=f"Last run percentile: {p}%")
            self.reset_button.grid()
        else:
            self.percentile_label.config(text="")
            self.reset_button.grid_remove()

        self.pause_button.config(text="Resume" if s["paused"] else "Pause")

    def big_button_click(self):
        name = self.current_tab_name()
        self.register_click_for_tab(name)

    def space_press(self, event=None):
        name = self.current_tab_name()
        self.register_click_for_tab(name)

    def register_click_for_tab(self, name):
        s = self.tab_states[name]

        if s["paused"]:
            return

        # If a run already finished (clicks > 0, not running), require user reset
        if not s["running"] and s["clicks"] > 0:
            return

        if not s["running"]:
            s["running"] = True
            s["start_time"] = time.time()
            s["clicks"] = 0

        s["clicks"] += 1
        elapsed = max(0.0, time.time() - s["start_time"])
        cps = (s["clicks"] / elapsed) if elapsed > 0 else 0.0

        self.stats_label.config(
            text=f"Clicks: {s['clicks']} | Time: {elapsed:.2f} | CPS: {cps:.2f}"
        )

    def toggle_pause(self):
        name = self.current_tab_name()
        s = self.tab_states[name]

        if not s["running"]:
            return

        if not s["paused"]:
            s["paused"] = True
            s["pause_time"] = time.time()
            self.pause_button.config(text="Resume")
        else:
            paused_duration = time.time() - s["pause_time"]
            s["start_time"] += paused_duration
            s["paused"] = False
            self.pause_button.config(text="Pause")

    def reset_current_tab(self):
        name = self.current_tab_name()
        s = self.tab_states[name]

        # For Infinite mode, finalize the run on reset if there were clicks
        if name == "Infinite" and s["clicks"] > 0:
            elapsed = (time.time() - s["start_time"]) if s["start_time"] > 0 else 0.0
            elapsed = max(0.0, elapsed)
            cps = (s["clicks"] / elapsed) if elapsed > 0 else 0.0
            self.finish_run_for_tab(name, cps, elapsed)

        # Clear only current run state; keep history (all_cps, total_time)
        s["clicks"] = 0
        s["running"] = False
        s["paused"] = False
        s["start_time"] = 0.0
        s["pause_time"] = 0.0

        self.stats_label.config(text="Clicks: 0 | Time: 0.00 | CPS: 0.00")
        self.percentile_label.config(text="")
        self.pause_button.config(text="Pause")
        self.reset_button.grid_remove()

        self.update_overall_footer()
        self.update_ui_from_state(name)

    def reset_all_tabs(self):
        for name in self.tabs_order:
            self.tab_states[name] = {
                "clicks": 0,
                "running": False,
                "paused": False,
                "start_time": 0.0,
                "pause_time": 0.0,
                "total_time": 0.0,
                "all_cps": [],
                "last_overall_update": 0.0
            }

        self.stats_label.config(text="Clicks: 0 | Time: 0.00 | CPS: 0.00")
        self.percentile_label.config(text="")
        self.pause_button.config(text="Pause")
        self.reset_button.grid_remove()
        self.footer.config(text="Total Time: 0.0s | Overall Avg CPS: 0.00")

    def percentile(self, cps):
        dist = [random.gauss(6, 2) for _ in range(5000)]
        dist.sort()
        count = sum(1 for x in dist if x <= cps)
        return round((count / len(dist)) * 100, 2)

    def finish_run_for_tab(self, name, cps, elapsed):
        s = self.tab_states[name]
        s["all_cps"].append(cps)
        s["total_time"] += elapsed
        s["running"] = False
        s["paused"] = False

        p = self.percentile(cps)
        self.percentile_label.config(text=f"Last run percentile: {p}%")
        self.reset_button.grid()
        self.update_overall_footer()

    def update_overall_footer(self):
        all_runs = []
        total_time = 0.0
        for s in self.tab_states.values():
            all_runs.extend(s["all_cps"])
            total_time += s["total_time"]
        avg = statistics.mean(all_runs) if all_runs else 0.0
        self.footer.config(
            text=f"Total Time: {round(total_time, 1)}s | Overall Avg CPS: {avg:.2f}"
        )

    def update_loop(self):
        now = time.time()
        name = self.current_tab_name()
        s = self.tab_states[name]

        if s["running"] and not s["paused"]:
            elapsed = max(0.0, time.time() - s["start_time"])
            cps = (s["clicks"] / elapsed) if elapsed > 0 else 0.0
            self.stats_label.config(
                text=f"Clicks: {s['clicks']} | Time: {elapsed:.2f} | CPS: {cps:.2f}"
            )
            mode = self.mode_seconds[name]
            if mode > 0 and elapsed >= mode:
                self.finish_run_for_tab(name, cps, elapsed)

        if now - self.last_overall_tick >= 1.0:
            self.update_overall_footer()
            self.last_overall_tick = now

        self.root.after(50, self.update_loop)

CPSTester()
