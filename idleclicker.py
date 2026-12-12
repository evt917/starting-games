import tkinter as tk
from tkinter import ttk
import random

class Game:
    def __init__(self, root):
        self.root = root
        self.root.title("clicker game")
        self.root.geometry("1000x1000")
        self.root.configure(bg="#1e1e2f")

        self.coins = 0
        self.gems = 0
        self.level = 1
        self.level_threshold = 100

        self.click_power = 1
        self.auto_power = 0
        self.gem_chance = 0.01
        self.gem_gen_power = 0

        self.prestige_points = 0
        self.prestige_multiplier = 1.0

        self.cost_click = 50
        self.cost_auto = 100
        self.cost_cursor = 150
        self.cost_factory = 600
        self.cost_lab = 2500
        self.cost_mine = 8000
        self.cost_bank = 20000

        self.cost_gem_boost = 500
        self.cost_gem_gen = 5
        self.cost_gem_luck = 8
        self.cost_gem_small_click = 6

        self.cost_prestige = 100000
        self.p_cost_click = 1
        self.p_cost_auto = 1
        self.p_cost_golden = 2
        self.p_cost_gems = 2

        self.cursors = 0
        self.factories = 0
        self.labs = 0
        self.mines = 0
        self.banks = 0

        self.p_click_level = 0
        self.p_auto_level = 0
        self.p_golden_level = 0
        self.p_gem_level = 0

        self.golden_button = None
        self.golden_active = False
        self.golden_multiplier = 1.0
        self.golden_timer = 0

        self.achievements = {
            "100_coins": False,
            "1000_coins": False,
            "10000_coins": False,
            "1_gem": False,
            "10_gems": False,
            "50_gems": False,
            "first_cursor": False,
            "first_factory": False,
            "first_lab": False,
            "first_mine": False,
            "first_bank": False,
            "first_prestige": False
        }

        self.build_ui()
        self.update_ui()
        self.auto_tick()

    def build_ui(self):
        self.tabs = ttk.Notebook(self.root)
        self.tabs.place(x=0, y=0, width=1000, height=1000)

        self.main_tab = tk.Frame(self.tabs, bg="#1e1e2f")
        self.build_tab = tk.Frame(self.tabs, bg="#11111b")
        self.gem_tab = tk.Frame(self.tabs, bg="#11111b")
        self.prestige_tab = tk.Frame(self.tabs, bg="#11111b")
        self.ach_tab = tk.Frame(self.tabs, bg="#1e1e2f")

        self.tabs.add(self.main_tab, text="Main")
        self.tabs.add(self.build_tab, text="Buildings")
        self.tabs.add(self.gem_tab, text="Gem Shop")
        self.tabs.add(self.prestige_tab, text="Prestige")
        self.tabs.add(self.ach_tab, text="Achievements")

        self.coin_label = tk.Label(self.main_tab, text="Coins: 0", font=("Segoe UI", 28, "bold"), fg="#f5f5f5", bg="#1e1e2f")
        self.coin_label.pack(pady=20)

        self.gem_label = tk.Label(self.main_tab, text="Gems: 0", font=("Segoe UI", 20), fg="#a0c4ff", bg="#1e1e2f")
        self.gem_label.pack()

        self.level_label = tk.Label(self.main_tab, text="Level: 1", font=("Segoe UI", 20), fg="#f9e2af", bg="#1e1e2f")
        self.level_label.pack(pady=10)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Bar.Horizontal.TProgressbar", troughcolor="#11111b", background="#89b4fa")
        self.progress = ttk.Progressbar(self.main_tab, length=600, style="Bar.Horizontal.TProgressbar")
        self.progress.pack(pady=10)

        self.click_button = tk.Button(self.main_tab, text="CLICK", font=("Segoe UI", 36, "bold"), fg="#11111b", bg="#f9e2af", activebackground="#f5c2e7", relief="flat", padx=40, pady=20, command=self.handle_click)
        self.click_button.pack(pady=40)

        self.canvas = tk.Canvas(self.main_tab, width=800, height=450, bg="#1e1e2f", highlightthickness=0)
        self.canvas.pack()

        self.golden_label = tk.Label(self.main_tab, text="", font=("Segoe UI", 16, "bold"), fg="#f9e2af", bg="#1e1e2f")
        self.golden_label.pack(pady=5)

        self.build_buildings_tab()
        self.build_gem_tab()
        self.build_prestige_tab()
        self.build_achievements_tab()

    def build_buildings_tab(self):
        self.btn_click = tk.Button(self.build_tab, text=f"Upgrade Click (+1)\nCost: {self.cost_click}", font=("Segoe UI", 14), fg="#f5f5f5", bg="#313244", relief="flat", width=22, height=3, command=self.upgrade_click)
        self.btn_click.pack(pady=10)

        self.btn_auto = tk.Button(self.build_tab, text=f"Auto Click (+1/sec)\nCost: {self.cost_auto}", font=("Segoe UI", 14), fg="#f5f5f5", bg="#313244", relief="flat", width=22, height=3, command=self.upgrade_auto)
        self.btn_auto.pack(pady=10)

        self.btn_cursor = tk.Button(self.build_tab, text=f"Cursor (+1 auto)\nCost: {self.cost_cursor}", font=("Segoe UI", 14), fg="#f5f5f5", bg="#313244", relief="flat", width=22, height=3, command=self.buy_cursor)
        self.btn_cursor.pack(pady=10)

        self.btn_factory = tk.Button(self.build_tab, text=f"Factory (+5 auto)\nCost: {self.cost_factory}", font=("Segoe UI", 14), fg="#f5f5f5", bg="#313244", relief="flat", width=22, height=3, command=self.buy_factory)
        self.btn_factory.pack(pady=10)

        self.btn_lab = tk.Button(self.build_tab, text=f"Lab (+20 auto)\nCost: {self.cost_lab}", font=("Segoe UI", 14), fg="#f5f5f5", bg="#313244", relief="flat", width=22, height=3, command=self.buy_lab)
        self.btn_lab.pack(pady=10)

        self.btn_mine = tk.Button(self.build_tab, text=f"Mine (+60 auto)\nCost: {self.cost_mine}", font=("Segoe UI", 14), fg="#f5f5f5", bg="#313244", relief="flat", width=22, height=3, command=self.buy_mine)
        self.btn_mine.pack(pady=10)

        self.btn_bank = tk.Button(self.build_tab, text=f"Bank (+200 auto)\nCost: {self.cost_bank}", font=("Segoe UI", 14), fg="#f5f5f5", bg="#313244", relief="flat", width=22, height=3, command=self.buy_bank)
        self.btn_bank.pack(pady=10)

    def build_gem_tab(self):
        self.gem_info = tk.Label(self.gem_tab, text="Gems are rare.\nThey slightly increase the chance of a powerful golden cookie.\nSome upgrades also generate gems slowly.", font=("Segoe UI", 12), fg="#f5f5f5", bg="#11111b", justify="left")
        self.gem_info.pack(pady=10)

        self.btn_gem_boost = tk.Button(self.gem_tab, text=f"Gem Drop Boost (+1% drop)\nCost: {self.cost_gem_boost} coins", font=("Segoe UI", 14), fg="#f5f5f5", bg="#313244", relief="flat", width=26, height=3, command=self.upgrade_gem_drop)
        self.btn_gem_boost.pack(pady=10)

        self.btn_gem_gen = tk.Button(self.gem_tab, text=f"Gem Generator (+0.01 gem/sec)\nCost: {self.cost_gem_gen} gems", font=("Segoe UI", 14), fg="#f5f5f5", bg="#313244", relief="flat", width=26, height=3, command=self.upgrade_gem_gen)
        self.btn_gem_gen.pack(pady=10)

        self.btn_gem_luck = tk.Button(self.gem_tab, text=f"Golden Luck (+tiny golden chance)\nCost: {self.cost_gem_luck} gems", font=("Segoe UI", 14), fg="#f5f5f5", bg="#313244", relief="flat", width=26, height=3, command=self.upgrade_gem_luck)
        self.btn_gem_luck.pack(pady=10)

        self.btn_gem_small_click = tk.Button(self.gem_tab, text=f"Shiny Click (+10% click)\nCost: {self.cost_gem_small_click} gems", font=("Segoe UI", 14), fg="#f5f5f5", bg="#313244", relief="flat", width=26, height=3, command=self.upgrade_gem_small_click)
        self.btn_gem_small_click.pack(pady=10)

    def build_prestige_tab(self):
        self.prestige_label = tk.Label(self.prestige_tab, text="Prestige resets coins, buildings, and basic upgrades.\nYou gain prestige points that give permanent bonuses.", font=("Segoe UI", 12), fg="#f5f5f5", bg="#11111b", justify="left")
        self.prestige_label.pack(pady=10)

        self.prestige_stats = tk.Label(self.prestige_tab, text="", font=("Segoe UI", 14), fg="#f5f5f5", bg="#11111b", justify="left")
        self.prestige_stats.pack(pady=10)

        self.btn_prestige = tk.Button(self.prestige_tab, text=f"Prestige Reset\nCost: {self.cost_prestige} coins", font=("Segoe UI", 16), fg="#f5f5f5", bg="#45475a", relief="flat", width=22, height=3, command=self.prestige)
        self.btn_prestige.pack(pady=20)

        self.btn_p_click = tk.Button(self.prestige_tab, text=f"Prestige Click (+10% click)\nCost: {self.p_cost_click} PP", font=("Segoe UI", 14), fg="#f5f5f5", bg="#313244", relief="flat", width=26, height=3, command=self.prestige_click_upgrade)
        self.btn_p_click.pack(pady=10)

        self.btn_p_auto = tk.Button(self.prestige_tab, text=f"Prestige Auto (+10% auto)\nCost: {self.p_cost_auto} PP", font=("Segoe UI", 14), fg="#f5f5f5", bg="#313244", relief="flat", width=26, height=3, command=self.prestige_auto_upgrade)
        self.btn_p_auto.pack(pady=10)

        self.btn_p_golden = tk.Button(self.prestige_tab, text=f"Prestige Golden (+stronger golden)\nCost: {self.p_cost_golden} PP", font=("Segoe UI", 14), fg="#f5f5f5", bg="#313244", relief="flat", width=26, height=3, command=self.prestige_golden_upgrade)
        self.btn_p_golden.pack(pady=10)

        self.btn_p_gems = tk.Button(self.prestige_tab, text=f"Prestige Gems (+gem gain)\nCost: {self.p_cost_gems} PP", font=("Segoe UI", 14), fg="#f5f5f5", bg="#313244", relief="flat", width=26, height=3, command=self.prestige_gem_upgrade)
        self.btn_p_gems.pack(pady=10)

    def build_achievements_tab(self):
        self.ach_list = tk.Label(self.ach_tab, text="", font=("Segoe UI", 18), fg="#f5f5f5", bg="#1e1e2f", justify="left")
        self.ach_list.pack(pady=20)

    def handle_click(self):
        base = self.click_power
        base *= 1 + 0.1 * self.p_click_level
        gain = int(base * self.prestige_multiplier * self.golden_multiplier)
        if gain < 1:
            gain = 1
        self.coins += gain
        if random.random() < self.gem_chance:
            self.gems += 1
            self.spawn_text("+1 Gem", "#89b4fa")
        else:
            self.spawn_text(f"+{gain}", "#f9e2af")
        self.check_level()
        self.check_achievements()
        self.update_ui()
        self.flash_button()

    def upgrade_click(self):
        if self.coins >= self.cost_click:
            self.coins -= self.cost_click
            self.click_power += 1
            self.cost_click = int(self.cost_click * 1.4)
            self.update_ui()

    def upgrade_auto(self):
        if self.coins >= self.cost_auto:
            self.coins -= self.cost_auto
            self.auto_power += 1
            self.cost_auto = int(self.cost_auto * 1.5)
            self.update_ui()

    def buy_cursor(self):
        if self.coins >= self.cost_cursor:
            self.coins -= self.cost_cursor
            self.cursors += 1
            self.auto_power += 1
            self.cost_cursor = int(self.cost_cursor * 1.3)
            self.check_achievements()
            self.update_ui()

    def buy_factory(self):
        if self.coins >= self.cost_factory:
            self.coins -= self.cost_factory
            self.factories += 1
            self.auto_power += 5
            self.cost_factory = int(self.cost_factory * 1.35)
            self.check_achievements()
            self.update_ui()

    def buy_lab(self):
        if self.coins >= self.cost_lab:
            self.coins -= self.cost_lab
            self.labs += 1
            self.auto_power += 20
            self.cost_lab = int(self.cost_lab * 1.4)
            self.check_achievements()
            self.update_ui()

    def buy_mine(self):
        if self.coins >= self.cost_mine:
            self.coins -= self.cost_mine
            self.mines += 1
            self.auto_power += 60
            self.cost_mine = int(self.cost_mine * 1.45)
            self.check_achievements()
            self.update_ui()

    def buy_bank(self):
        if self.coins >= self.cost_bank:
            self.coins -= self.cost_bank
            self.banks += 1
            self.auto_power += 200
            self.cost_bank = int(self.cost_bank * 1.5)
            self.check_achievements()
            self.update_ui()

    def upgrade_gem_drop(self):
        if self.coins >= self.cost_gem_boost:
            self.coins -= self.cost_gem_boost
            self.gem_chance += 0.01
            self.cost_gem_boost = int(self.cost_gem_boost * 2)
            self.update_ui()

    def upgrade_gem_gen(self):
        if self.gems >= self.cost_gem_gen:
            self.gems -= self.cost_gem_gen
            self.gem_gen_power += 0.01
            self.cost_gem_gen = int(self.cost_gem_gen * 2)
            self.update_ui()

    def upgrade_gem_luck(self):
        if self.gems >= self.cost_gem_luck:
            self.gems -= self.cost_gem_luck
            self.p_golden_level += 1
            self.cost_gem_luck = int(self.cost_gem_luck * 2)
            self.update_ui()

    def upgrade_gem_small_click(self):
        if self.gems >= self.cost_gem_small_click:
            self.gems -= self.cost_gem_small_click
            self.p_click_level += 1
            self.cost_gem_small_click = int(self.cost_gem_small_click * 2)
            self.update_ui()

    def prestige(self):
        if self.coins >= self.cost_prestige:
            self.prestige_points += 1
            self.prestige_multiplier = 1.0 + 0.25 * self.prestige_points
            self.coins = 0
            self.gems = 0
            self.level = 1
            self.level_threshold = 100
            self.click_power = 1
            self.auto_power = 0
            self.cursors = 0
            self.factories = 0
            self.labs = 0
            self.mines = 0
            self.banks = 0
            self.gem_chance = 0.01
            self.gem_gen_power = 0
            self.cost_click = 50
            self.cost_auto = 100
            self.cost_cursor = 150
            self.cost_factory = 600
            self.cost_lab = 2500
            self.cost_mine = 8000
            self.cost_bank = 20000
            self.cost_gem_boost = 500
            self.cost_gem_gen = 5
            self.cost_gem_luck = 8
            self.cost_gem_small_click = 6
            self.cost_prestige = int(self.cost_prestige * 2.5)
            self.achievements["first_prestige"] = True
            self.update_ui()
            self.update_achievements()

    def prestige_click_upgrade(self):
        if self.prestige_points >= self.p_cost_click:
            self.prestige_points -= self.p_cost_click
            self.p_click_level += 1
            self.p_cost_click += 1
            self.update_ui()

    def prestige_auto_upgrade(self):
        if self.prestige_points >= self.p_cost_auto:
            self.prestige_points -= self.p_cost_auto
            self.p_auto_level += 1
            self.p_cost_auto += 1
            self.update_ui()

    def prestige_golden_upgrade(self):
        if self.prestige_points >= self.p_cost_golden:
            self.prestige_points -= self.p_cost_golden
            self.p_golden_level += 1
            self.p_cost_golden += 2
            self.update_ui()

    def prestige_gem_upgrade(self):
        if self.prestige_points >= self.p_cost_gems:
            self.prestige_points -= self.p_cost_gems
            self.p_gem_level += 1
            self.p_cost_gems += 2
            self.update_ui()

    def check_level(self):
        if self.coins >= self.level_threshold:
            self.level += 1
            self.level_threshold = int(self.level_threshold * 1.7)

    def check_achievements(self):
        if self.coins >= 100 and not self.achievements["100_coins"]:
            self.achievements["100_coins"] = True
        if self.coins >= 1000 and not self.achievements["1000_coins"]:
            self.achievements["1000_coins"] = True
        if self.coins >= 10000 and not self.achievements["10000_coins"]:
            self.achievements["10000_coins"] = True
        if self.gems >= 1 and not self.achievements["1_gem"]:
            self.achievements["1_gem"] = True
        if self.gems >= 10 and not self.achievements["10_gems"]:
            self.achievements["10_gems"] = True
        if self.gems >= 50 and not self.achievements["50_gems"]:
            self.achievements["50_gems"] = True
        if self.cursors >= 1 and not self.achievements["first_cursor"]:
            self.achievements["first_cursor"] = True
        if self.factories >= 1 and not self.achievements["first_factory"]:
            self.achievements["first_factory"] = True
        if self.labs >= 1 and not self.achievements["first_lab"]:
            self.achievements["first_lab"] = True
        if self.mines >= 1 and not self.achievements["first_mine"]:
            self.achievements["first_mine"] = True
        if self.banks >= 1 and not self.achievements["first_bank"]:
            self.achievements["first_bank"] = True
        self.update_achievements()

    def update_achievements(self):
        text = ""
        names = {
            "100_coins": "100 Coins",
            "1000_coins": "1,000 Coins",
            "10000_coins": "10,000 Coins",
            "1_gem": "First Gem",
            "10_gems": "10 Gems",
            "50_gems": "50 Gems",
            "first_cursor": "First Cursor",
            "first_factory": "First Factory",
            "first_lab": "First Lab",
            "first_mine": "First Mine",
            "first_bank": "First Bank",
            "first_prestige": "First Prestige"
        }
        for k, v in self.achievements.items():
            if v:
                text += f"✓ {names[k]}\n"
        self.ach_list.config(text=text)

    def update_ui(self):
        self.coin_label.config(text=f"Coins: {self.coins}")
        self.gem_label.config(text=f"Gems: {self.gems}")
        self.level_label.config(text=f"Level: {self.level}")
        self.progress["value"] = min(100, int(self.coins / self.level_threshold * 100))

        self.btn_click.config(text=f"Upgrade Click (+1)\nCost: {self.cost_click}")
        self.btn_auto.config(text=f"Auto Click (+1/sec)\nCost: {self.cost_auto}")
        self.btn_cursor.config(text=f"Cursor (+1 auto)\nCost: {self.cost_cursor}")
        self.btn_factory.config(text=f"Factory (+5 auto)\nCost: {self.cost_factory}")
        self.btn_lab.config(text=f"Lab (+20 auto)\nCost: {self.cost_lab}")
        self.btn_mine.config(text=f"Mine (+60 auto)\nCost: {self.cost_mine}")
        self.btn_bank.config(text=f"Bank (+200 auto)\nCost: {self.cost_bank}")

        self.btn_gem_boost.config(text=f"Gem Drop Boost (+1% drop)\nCost: {self.cost_gem_boost} coins")
        self.btn_gem_gen.config(text=f"Gem Generator (+0.01 gem/sec)\nCost: {self.cost_gem_gen} gems")
        self.btn_gem_luck.config(text=f"Golden Luck (+tiny golden chance)\nCost: {self.cost_gem_luck} gems")
        self.btn_gem_small_click.config(text=f"Shiny Click (+10% click)\nCost: {self.cost_gem_small_click} gems")

        self.btn_prestige.config(text=f"Prestige Reset\nCost: {self.cost_prestige} coins")
        self.btn_p_click.config(text=f"Prestige Click (+10% click)\nCost: {self.p_cost_click} PP")
        self.btn_p_auto.config(text=f"Prestige Auto (+10% auto)\nCost: {self.p_cost_auto} PP")
        self.btn_p_golden.config(text=f"Prestige Golden (+stronger golden)\nCost: {self.p_cost_golden} PP")
        self.btn_p_gems.config(text=f"Prestige Gems (+gem gain)\nCost: {self.p_cost_gems} PP")

        p_text = f"Prestige Points: {self.prestige_points}\n"
        p_text += f"Prestige Multiplier: x{self.prestige_multiplier:.2f}\n"
        p_text += f"Click Bonus Levels: {self.p_click_level}\n"
        p_text += f"Auto Bonus Levels: {self.p_auto_level}\n"
        p_text += f"Golden Bonus Levels: {self.p_golden_level}\n"
        p_text += f"Gem Bonus Levels: {self.p_gem_level}\n"
        self.prestige_stats.config(text=p_text)

        if self.golden_active:
            self.golden_label.config(text=f"Golden Cookie Active! x{self.golden_multiplier:.1f} for {self.golden_timer}s")
        else:
            self.golden_label.config(text="")

    def flash_button(self):
        self.click_button.config(bg="#f5c2e7")
        self.root.after(80, lambda: self.click_button.config(bg="#f9e2af"))

    def spawn_text(self, text, color):
        x = random.randint(200, 600)
        y = 260
        item = self.canvas.create_text(x, y, text=text, fill=color, font=("Segoe UI", 24, "bold"))
        self.animate_text(item)

    def animate_text(self, item, dy=-2, alpha=1.0):
        if alpha <= 0:
            self.canvas.delete(item)
            return
        self.canvas.move(item, 0, dy)
        r = int(255 * alpha)
        g = int(255 * alpha)
        b = int(255 * alpha)
        self.canvas.itemconfig(item, fill=f"#{r:02x}{g:02x}{b:02x}")
        self.root.after(30, lambda: self.animate_text(item, dy, alpha - 0.05))

    def maybe_spawn_golden(self):
        if self.golden_button is not None or self.golden_active:
            return
        base_chance = 0.0008
        gem_bonus = 0.00005 * (self.p_golden_level + self.p_gem_level)
        chance = base_chance + gem_bonus
        if random.random() < chance:
            self.golden_button = tk.Button(self.main_tab, text="GOLDEN COOKIE!", font=("Segoe UI", 18, "bold"), fg="#11111b", bg="#f5c2e7", activebackground="#f9e2af", relief="flat", command=self.activate_golden)
            self.golden_button.place(x=350, y=50, width=250, height=60)

    def activate_golden(self):
        if self.golden_button is not None:
            self.golden_button.destroy()
            self.golden_button = None
        self.golden_active = True
        base_mult = 5.0
        extra = 1.0 + 0.5 * self.p_golden_level
        self.golden_multiplier = base_mult * extra
        self.golden_timer = 15
        lump = int(self.coins * 0.2) + 500
        self.coins += lump
        self.spawn_text(f"+{lump}", "#f5e0dc")
        self.update_ui()

    def golden_tick(self):
        if self.golden_active:
            self.golden_timer -= 1
            if self.golden_timer <= 0:
                self.golden_active = False
                self.golden_multiplier = 1.0
        self.update_ui()

    def auto_tick(self):
        auto_base = self.auto_power
        auto_base *= 1 + 0.1 * self.p_auto_level
        gain = int(auto_base * self.prestige_multiplier * self.golden_multiplier)
        if gain > 0:
            self.coins += gain
        if self.gem_gen_power > 0:
            gem_gain = self.gem_gen_power * (1 + 0.1 * self.p_gem_level)
            self.gems += gem_gain
            self.gems = round(self.gems, 2)
        self.check_level()
        self.check_achievements()
        self.maybe_spawn_golden()
        self.golden_tick()
        self.update_ui()
        self.root.after(1000, self.auto_tick)

root = tk.Tk()
Game(root)
root.mainloop()
