import tkinter as tk
import random
import math
import time
from datetime import datetime, timedelta

# --------- Config ---------
TITLE = "🎉 New Year's 2027 Countdown 🎉"
BG = "#0e0e1a"
FG = "#ffffff"
ACCENT = "#ff4df0"
CONFETTI_COLORS = ["#ff4df0", "#4df0ff", "#ffd24d", "#7cff7c", "#ff7c7c", "#b78cff", "#4dffb7"]
FONT_MAIN = ("Comic Sans MS", 52, "bold")
FONT_SUB = ("Comic Sans MS", 20, "bold")
FONT_FALLBACK_MAIN = ("Arial", 52, "bold")
FONT_FALLBACK_SUB = ("Arial", 20, "bold")

# Milestones in seconds (hours and minutes)
HOUR_MILESTONES = [24, 12, 6, 3, 2, 1]           # hours
MINUTE_MILESTONES = [30, 15, 5, 2, 1]            # minutes

# --------- Utility ---------
def next_new_year_local():
    now = datetime.now()
    year = now.year + 1 if (now.month, now.day) > (1, 1) or (now.month == 1 and now.day == 1 and now.hour >= 0) else now.year
    target = datetime(year, 1, 1, 0, 0, 0)
    # If we're already past Jan 1 of this year, we go to Jan 1 next year
    if now >= datetime(now.year, 1, 1, 0, 0, 0):
        target = datetime(now.year + 1, 1, 1, 0, 0, 0)
    return target

def format_dhms(seconds):
    seconds = max(0, int(seconds))
    d = seconds // 86400
    h = (seconds % 86400) // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    parts = []
    if d: parts.append(f"{d}d")
    parts.append(f"{h:02}h")
    parts.append(f"{m:02}m")
    parts.append(f"{s:02}s")
    return " ".join(parts)

def has_comic_sans(root):
    try:
        return "Comic Sans MS" in set(root.tk.call("font", "families"))
    except:
        return False

# --------- Confetti Engine ---------
class Confetti:
    def __init__(self, canvas, width, height, count=400, grand=True):
        self.canvas = canvas
        self.width = width
        self.height = height
        self.items = []
        self.active = True
        self.gravity = 0.25 if grand else 0.18
        self.wind = random.uniform(-0.05, 0.05)
        self.drag = 0.995
        self.spawn(count, grand)

    def spawn(self, count, grand):
        for _ in range(count):
            x = random.uniform(0, self.width)
            y = random.uniform(-50, -5)  # fall in from top
            size = random.uniform(6, 16) if grand else random.uniform(5, 12)
            color = random.choice(CONFETTI_COLORS)
            vx = random.uniform(-2.5, 2.5)
            vy = random.uniform(0.5, 2.5)
            rot = random.uniform(0, math.pi*2)
            rotv = random.uniform(-0.2, 0.2)
            shape = random.choice(["oval", "rect", "tri"])
            # Keep particle state and the canvas ID
            item_id = self._draw(shape, x, y, size, rot, color)
            self.items.append([shape, x, y, vx, vy, size, rot, rotv, color, item_id])

    def _draw(self, shape, x, y, size, rot, color):
        if shape == "oval":
            return self.canvas.create_oval(x, y, x+size, y+size, fill=color, outline="")
        elif shape == "rect":
            return self.canvas.create_rectangle(x, y, x+size, y+size, fill=color, outline="")
        else:  # triangle
            # simple upright triangle; rotation approximated by jitter
            p1 = (x, y)
            p2 = (x+size, y)
            p3 = (x+size/2, y-size)
            return self.canvas.create_polygon(*p1, *p2, *p3, fill=color, outline="")

    def step(self):
        if not self.active:
            return False
        still_moving = False
        for i in range(len(self.items)):
            shape, x, y, vx, vy, size, rot, rotv, color, item_id = self.items[i]
            # physics
            vy += self.gravity
            vx += self.wind
            vx *= self.drag
            vy *= self.drag
            x += vx
            y += vy
            rot += rotv
            # update drawing
            if shape == "oval":
                self.canvas.coords(item_id, x, y, x+size, y+size)
            elif shape == "rect":
                # simulate rotation by slightly skewing width/height
                w = size * (1 + 0.2*math.sin(rot))
                h = size * (1 + 0.2*math.cos(rot))
                self.canvas.coords(item_id, x, y, x+w, y+h)
            else:
                # triangle jitter
                jitter = 0.25*size*math.sin(rot)
                p1 = (x, y)
                p2 = (x+size, y+jitter*0.2)
                p3 = (x+size/2 + jitter*0.2, y-size)
                self.canvas.coords(item_id, *p1, *p2, *p3)
            # recycle if off-screen
            if y < self.height + 40:
                still_moving = True
            else:
                # let it fade out near bottom
                pass
            # stash
            self.items[i] = [shape, x, y, vx, vy, size, rot, rotv, color, item_id]
        if not still_moving:
            self.active = False
        return self.active

# --------- App ---------
class CountdownApp:
    def __init__(self, root):
        self.root = root
        self.root.title(TITLE)
        self.root.configure(bg=BG)
        self.root.geometry("900x600")
        self.root.minsize(700, 480)

        self.has_cs = has_comic_sans(root)
        self.font_main = FONT_MAIN if self.has_cs else FONT_FALLBACK_MAIN
        self.font_sub = FONT_SUB if self.has_cs else FONT_FALLBACK_SUB

        # Title
        self.title = tk.Label(root, text="New Year’s Countdown", bg=BG, fg=ACCENT, font=self.font_sub)
        self.title.pack(pady=(18, 8))

        # Countdown label
        self.count_label = tk.Label(root, text="--:--:--", bg=BG, fg=FG, font=self.font_main)
        self.count_label.pack(pady=(10, 6))

        # Info
        self.info_label = tk.Label(root, text="are you excited for 2027?", bg=BG, fg="#c9c9ff", font=self.font_sub)
        self.info_label.pack(pady=(0, 12))

        # Canvas for confetti
        self.canvas = tk.Canvas(root, bg=BG, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # Resize handling to keep confetti bounds correct
        self.canvas.bind("<Configure>", self.on_resize)

        # Timing
        self.target = next_new_year_local()
        self.fired = set()
        self.confettis = []  # active confetti animations
        self.update_loop()
        self.animate_loop()

    def on_resize(self, event):
        self.canvas_w = event.width
        self.canvas_h = event.height

    def remaining_seconds(self):
        now = datetime.now()
        return max(0, int((self.target - now).total_seconds()))

    def check_milestones(self, remain):
        # Hour milestones
        for h in HOUR_MILESTONES:
            s = h * 3600
            if remain == s and s not in self.fired:
                self.fired.add(s)
                self.sprinkle(grand=True, label=f"{h} hours left! 🎉")

        # Minute milestones (skip if we already hit a matching hour)
        for m in MINUTE_MILESTONES:
            s = m * 60
            # Only trigger when under 1 hour to avoid clutter
            if remain == s and s not in self.fired:
                self.fired.add(s)
                self.sprinkle(grand=True, label=f"{m} minutes left! 🎉")

        # Final zero: Happy New Year
        if remain == 0 and "NY" not in self.fired:
            self.fired.add("NY")
            self.sprinkle(grand=True, label="Happy New Year! 🥳", mega=True)

    def sprinkle(self, grand=True, label="", mega=False):
        # Flash the info label with milestone text
        if label:
            self.info_label.config(text=label)
            self.root.after(4000, lambda: self.info_label.config(text="are u excited for a new year?"))

        # Create multiple confetti waves for a GRAND vibe
        waves = 3 if grand else 1
        if mega:
            waves = 5

        w = getattr(self, "canvas_w", self.canvas.winfo_width())
        h = getattr(self, "canvas_h", self.canvas.winfo_height())
        for _ in range(waves):
            count = 500 if mega else 360
            self.confettis.append(Confetti(self.canvas, w, h, count=count, grand=True))

    def update_loop(self):
        remain = self.remaining_seconds()
        self.count_label.config(text=format_dhms(remain))
        self.check_milestones(remain)
        # Update every 250 ms for snappier display
        self.root.after(250, self.update_loop)

    def animate_loop(self):
        # Step all confetti animations
        alive = []
        for conf in self.confettis:
            if conf.step():
                alive.append(conf)
            else:
                # Cleanup particles when finished
                for _, _, _, _, _, _, _, _, _, item_id in conf.items:
                    self.canvas.delete(item_id)
        self.confettis = alive
        self.root.after(16, self.animate_loop)  # ~60 FPS

def main():
    root = tk.Tk()
    app = CountdownApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
