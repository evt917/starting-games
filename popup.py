import tkinter as tk
import random
import traceback

MESSAGE = "told u not to run it"
INTERVAL_MS = 900000 # milliseconds between automatic spawns 
WINDOW_W = 300 #window sizes
WINDOW_H = 120
DUPLICATE_LIMIT = None    # limit for duplicates of message (None for no limit)
MAX_TOTAL = None        #max total popups (None for no limit)
REPLICATE_ON_CLOSE = 10  #how much to replicate when popup closed

MOVE_INTERVAL = 30
MIN_SPEED = 4
MAX_SPEED = 20

class PopupSpawner:
    def __init__(self, root):
        self.root = root
        self.count = 0              
        self.windows = []             
        self.running = True

  
        root.update_idletasks()
        root.update()


        self.ctrl = tk.Toplevel(root)
        self.ctrl.title("why would you run this") #default "spawner control"
        self.ctrl.geometry("320x110+20+20")
        tk.Label(self.ctrl, text="don't close a popup :) ").pack(pady=(8,0)) #extra info, change to make more scary
        

        try:
            self.ctrl.attributes("-topmost", True)
            self.ctrl.lift()
        except Exception:
            pass
        # start the regular spawn loop
        self.root.after(0, self.spawn)

    def stop(self):
        self.running = False
        # close all spawned windows
        for w in list(self.windows):
            try:
                w.destroy()
            except Exception:
                pass
        self.windows.clear()
        try:
            self.ctrl.destroy()
        except Exception:
            pass
        try:
            self.root.quit()
        except Exception:
            pass

    def spawn(self):
        try:
            if not self.running:
                return
            if MAX_TOTAL is not None and self.count >= MAX_TOTAL:
                return
       
            self._create_popup()
        except Exception:
            print("Error while spawning popup:")
            traceback.print_exc()
        finally:
            try:
                self.root.after(INTERVAL_MS, self.spawn)
            except Exception:
                pass

    def _create_popup(self):
     
        if MAX_TOTAL is not None and self.count >= MAX_TOTAL:
            return

  
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()

        x = random.randint(0, max(0, sw - WINDOW_W))
        y = random.randint(0, max(0, sh - WINDOW_H))
        win = tk.Toplevel(self.root)
        win.title("Message")
        win.geometry(f"{WINDOW_W}x{WINDOW_H}+{x}+{y}")
        try:
            win.attributes("-topmost", True)
        except Exception:
            pass
        try:
            win.lift()
        except Exception:
            pass

        win.configure(bg=random.choice(["#fff0f0", "#f0fff0", "#f0f8ff", "#fffaf0"]))
        tk.Label(win, text=MESSAGE, font=("Arial", 14), bg=win["bg"]).pack(expand=True)
   

        dx = random.choice([-1, 1]) * random.randint(MIN_SPEED, MAX_SPEED)
        dy = random.choice([-1, 1]) * random.randint(MIN_SPEED, MAX_SPEED)

        def move():
            nonlocal dx, dy

            if not self.running or not win.winfo_exists():
                return

            try:
                geom = win.geometry()
                parts = geom.split("+")
                pos_x = int(parts[1])
                pos_y = int(parts[2])
            except:
                return

            pos_x += dx
            pos_y += dy

            if pos_x <= 0 or pos_x >= sw - WINDOW_W:
                dx *= -1
            if pos_y <= 0 or pos_y >= sh - WINDOW_H:
                dy *= -1

            win.geometry(f"{WINDOW_W}x{WINDOW_H}+{pos_x}+{pos_y}")
            win.after(MOVE_INTERVAL, move)

        move()


        def on_close(w=win):
            try:
                if w in self.windows:
                    self.windows.remove(w)
            except ValueError:
                pass
            try:
                w.destroy()
            except Exception:
                pass
            
            self.root.after(0, self._replicate_on_close)

        win.protocol("WM_DELETE_WINDOW", on_close)
        self.windows.append(win)
        self.count += 1

    def _replicate_on_close(self):
       
        to_create = REPLICATE_ON_CLOSE
        if MAX_TOTAL is not None:
            remaining = MAX_TOTAL - self.count
            if remaining <= 0:
                return
            to_create = min(to_create, remaining)
        for _ in range(to_create):
        
            self._create_popup()

def main():
    root = tk.Tk()
    root.withdraw()  
    spawner = PopupSpawner(root)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        spawner.stop()

if __name__ == "__main__":
    main()

# to make this truly lethal, remove spawner control:
'''stop_btn = tk.Button(self.ctrl, text="Stop", command=self.stop) [[[THIS WHOLE THING IS THE STOP BUTTON.]]]
stop_btn.pack(pady=6) 
tk.Label(self.ctrl, text=f"Max total popups cap: {MAX_TOTAL}").pack(pady=(0,6))
self.ctrl.protocol("WM_DELETE_WINDOW", self.stop)'''
# TO HIDE THE TOP BAR: self.ctrl.overrideredirect(True), NOT NEEDED WHEN STOP BUTTON REMOVED