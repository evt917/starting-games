import tkinter as tk
from tkinter import ttk
import math

# main window
root = tk.Tk()
root.title("Enter your Phone Number:")

# start with 0
current_value = tk.StringVar(value="0")

# display (readonly so user can't type)
screen = tk.Entry(root, textvariable=current_value, font=("Arial", 24),
                  justify="center", width=15, state="readonly")
screen.grid(row=0, column=0, columnspan=4, pady=10)

# operations
def apply_operation(op):
    try:
        val = float(current_value.get())
        if op == "x2":
            val *= 2
        elif op == "/3":
            val /= 3
        elif op == "+5":
            val += 5
        elif op == "-12":
            val -= 12
        elif op == "sin":
            val = math.sin(val)
        elif op == "log10":
            if val <= 0:
                val = "Error"
            else:
                val = math.log10(val)
        elif op == "^3":
            val = val ** 3
        elif op == "neg":
            val = -val
        current_value.set(str(val))
    except Exception:
        current_value.set("Error")

# reset
def reset():
    current_value.set("0")

# regular operations
reg_ops = [("x2", 1, 0), ("/3", 1, 1), ("+5", 1, 2), ("-12", 1, 3)]
for text, r, c in reg_ops:
    tk.Button(root, text=text, width=8, height=2, bg="white",
              command=lambda op=text: apply_operation(op)).grid(row=r, column=c, padx=5, pady=5)

# scientific operations
scien_ops = [("sin", 2, 0), ("log10", 2, 1), ("^3", 2, 2), ("neg", 2, 3)]
for text, r, c in scien_ops:
    tk.Button(root, text=text, width=8, height=2, bg="red", fg="white",
              command=lambda op=text: apply_operation(op)).grid(row=r, column=c, padx=5, pady=5)

# reset button
tk.Button(root, text="Reset", width=35, height=2, bg="lightgray",
          command=reset).grid(row=3, column=0, columnspan=4, pady=10)

#u only get 8 minutes
msg = tk.Label(root, text="You have five minutes to finish or you'll be logged out.",
               font=("ComicSansMS", 10), fg="red")
msg.grid(row=4, column=0, columnspan=4, pady=5)

bomb = tk.Label(root, text="💣", font=("Arial", 36))
bomb.grid(row=5, column=0, columnspan=4, pady=5)

progress = ttk.Progressbar(root, length=300, mode="determinate")
progress.grid(row=6, column=0, columnspan=4, pady=5)

countdown_label = tk.Label(root, text="", font=("Arial", 16))
countdown_label.grid(row=7, column=0, columnspan=4, pady=5)

# total time count
total_time = 5 * 60
progress["maximum"] = total_time

def update_timer(remaining):
    if remaining >= 0:
        mins, secs = divmod(remaining, 60)
        countdown_label.config(text=f"{mins:02d}:{secs:02d}")
        progress["value"] = total_time - remaining
        root.after(1000, update_timer, remaining - 1)
    else:
        countdown_label.config(text="lol Time's up!")
        root.destroy()  # destroy tkinter window

# start countdown
update_timer(total_time)

# tkinter main window
root.mainloop()
