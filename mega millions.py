import tkinter as tk
import random

def roll_dice(n, sides=70):
    nums = random.sample(range(1, sides + 1), n)
    nums.sort()
    return nums

def roll_mega(sides=25):
    return random.randint(1, sides)

def prize(matches, mega):
    if mega:
        if matches == 5: return 600000000
        if matches == 4: return 10000
        if matches == 3: return 200
        if matches == 2: return 10
        if matches == 1: return 4
        return 2
    else:
        if matches == 5: return 1000000
        if matches == 4: return 500
        if matches == 3: return 10
        return 0

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Mega Millions")
        self.balance = 0
        self.random_mode = False

        self.frame_start = tk.Frame(root)
        self.frame_start.pack(expand=True)

        self.btn_input = tk.Button(self.frame_start, text="Self Enter", font=("Arial", 20), width=12, command=self.self_enter)
        self.btn_random = tk.Button(self.frame_start, text="Random", font=("Arial", 20), width=12, command=self.random_ticket)
        self.btn_input.grid(row=0, column=0, padx=20, pady=20)
        self.btn_random.grid(row=0, column=1, padx=20, pady=20)

        self.frame_game = tk.Frame(root)

        self.error_label = tk.Label(self.frame_game, font=("Arial", 14), fg="red")
        self.error_label.grid(row=0, column=0, columnspan=7, pady=5)

        tk.Label(self.frame_game, text="Enter:", font=("Arial", 16)).grid(row=1, column=0, sticky="w", pady=5)
        self.entries = []
        for i in range(5):
            e = tk.Entry(self.frame_game, width=4, font=("Arial", 20), justify="center")
            e.grid(row=1, column=i+1, padx=5)
            self.entries.append(e)

        self.mega_entry = tk.Entry(self.frame_game, width=4, font=("Arial", 20), fg="blue", justify="center")
        self.mega_entry.grid(row=1, column=6, padx=10)

        tk.Label(self.frame_game, text="Winning #:", font=("Arial", 16)).grid(row=2, column=0, sticky="w", pady=5)
        self.draw_boxes = []
        for i in range(5):
            d = tk.Entry(self.frame_game, width=4, font=("Arial", 20), justify="center", state="readonly")
            d.grid(row=2, column=i+1, padx=5)
            self.draw_boxes.append(d)

        self.draw_mega = tk.Entry(self.frame_game, width=4, font=("Arial", 20), fg="blue", justify="center", state="readonly")
        self.draw_mega.grid(row=2, column=6, padx=10)

        self.run_button = tk.Button(self.frame_game, text="Run", font=("Arial", 18), command=self.run)
        self.run_button.grid(row=3, column=0, columnspan=7, pady=15)

        self.switch_button = tk.Button(self.frame_game, text="", font=("Arial", 14), command=self.switch_mode)
        self.switch_button.grid(row=4, column=0, columnspan=7, pady=5)

        self.result_label = tk.Label(self.frame_game, font=("Arial", 20), text="Win: $0")
        self.result_label.grid(row=5, column=0, columnspan=7, pady=(5, 0))

        self.fade_label = tk.Label(self.frame_game, font=("Arial", 18), fg="green")
        self.fade_label.grid(row=6, column=0, columnspan=7, pady=(0, 10))

        self.balance_label = tk.Label(root, text="Balance: $0", font=("Arial", 14))
        self.balance_label.place(x=10, y=10)

    def show_game(self):
        self.frame_start.pack_forget()
        self.frame_game.pack(expand=True)

    def set_readonly(self, state):
        for e in self.entries:
            e.config(state=state)
        self.mega_entry.config(state=state)

    def self_enter(self):
        self.random_mode = False
        self.set_readonly("normal")
        for e in self.entries:
            e.delete(0, tk.END)
        self.mega_entry.delete(0, tk.END)
        self.error_label.config(text="")
        self.switch_button.config(text="Switch to Random")
        self.show_game()

    def random_ticket(self):
        self.random_mode = True
        self.switch_button.config(text="Switch to Self Enter")
        self.show_game()
        self.generate_random_ticket()

    def switch_mode(self):
        if self.random_mode:
            self.self_enter()
        else:
            self.random_ticket()

    def generate_random_ticket(self):
        nums = roll_dice(5)
        for i in range(5):
            self.entries[i].config(state="normal")
            self.entries[i].delete(0, tk.END)
            self.entries[i].insert(0, str(nums[i]))
            self.entries[i].config(state="readonly")

        m = roll_mega()
        self.mega_entry.config(state="normal")
        self.mega_entry.delete(0, tk.END)
        self.mega_entry.insert(0, str(m))
        self.mega_entry.config(state="readonly")

    def fadeaway(self, text, steps=10):
        if steps <= 0:
            self.fade_label.config(text="")
            return
        self.fade_label.config(text=text)
        self.fade_label.after(80, lambda: self.fadeaway(text, steps - 1))

    def validate_numbers(self, nums, mega):
        if nums != sorted(nums):
            return False
        if len(nums) != len(set(nums)):
            return False
        for n in nums:
            if n < 1 or n > 70:
                return False
        if mega < 1 or mega > 25:
            return False
        return True

    def run(self):
        self.error_label.config(text="")

        if self.random_mode:
            self.generate_random_ticket()

        try:
            guesses = [int(e.get()) for e in self.entries]
            guesses = sorted(guesses)
            mega_guess = int(self.mega_entry.get())
        except:
            self.error_label.config(text="Invalid input.")
            return

        if not self.validate_numbers(guesses, mega_guess):
            self.error_label.config(text="Invalid input.")
            return

        draw = roll_dice(5)
        mega_draw = roll_mega()

        if draw != sorted(draw) or len(draw) != len(set(draw)):
            self.error_label.config(text="Invalid drawing.")
            return

        for i in range(5):
            self.draw_boxes[i].config(state="normal")
            self.draw_boxes[i].delete(0, tk.END)
            self.draw_boxes[i].insert(0, str(draw[i]))
            self.draw_boxes[i].config(state="readonly")

        self.draw_mega.config(state="normal")
        self.draw_mega.delete(0, tk.END)
        self.draw_mega.insert(0, str(mega_draw))
        self.draw_mega.config(state="readonly")

        matches = 0
        for g, d in zip(guesses, draw):
            if g == d:
                matches += 1

        mega_match = (mega_guess == mega_draw)

        win = prize(matches, mega_match)
        self.balance -= 2
        self.balance += win

        self.result_label.config(text="Win: $" + str(win))
        self.balance_label.config(text="Balance: $" + str(self.balance))

        if win > 0:
            self.fadeaway("+" + str(win))

root = tk.Tk()
root.geometry("700x460")
App(root)
root.mainloop()
