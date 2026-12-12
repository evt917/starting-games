import tkinter as tk
import random


def apply_move(board, r, c):
    n = len(board)
    deltas = [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)]
    for dr, dc in deltas:
        rr, cc = r + dr, c + dc
        if 0 <= rr < n and 0 <= cc < n:
            board[rr][cc] = not board[rr][cc]


def generate_random_solvable(n):
    board = [[True for _ in range(n)] for _ in range(n)]
    moves = random.randint(n, n * n)
    solution = []
    for _ in range(moves):
        r = random.randint(0, n - 1)
        c = random.randint(0, n - 1)
        apply_move(board, r, c)
        solution.append((r, c))
    return board, solution


def solve_board(board):
    n = len(board)
    variable_count = n * n
    equations = []

    for r in range(n):
        for c in range(n):
            row = 0
            for dr, dc in [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)]:
                rr, cc = r + dr, c + dc
                if 0 <= rr < n and 0 <= cc < n:
                    row ^= 1 << (rr * n + cc)
            target = 0 if board[r][c] else 1
            equations.append(row | (target << variable_count))

    pivot_row = 0
    pivot_columns = []
    for column in range(variable_count):
        pivot = next(
            (row for row in range(pivot_row, variable_count)
             if equations[row] & (1 << column)),
            None
        )
        if pivot is None:
            continue
        equations[pivot_row], equations[pivot] = (
            equations[pivot], equations[pivot_row]
        )
        for row in range(variable_count):
            if row != pivot_row and equations[row] & (1 << column):
                equations[row] ^= equations[pivot_row]
        pivot_columns.append(column)
        pivot_row += 1

    variable_mask = (1 << variable_count) - 1
    for equation in equations:
        if equation & variable_mask == 0 and equation & (1 << variable_count):
            return None

    moves = [False] * variable_count
    for row, column in enumerate(pivot_columns):
        moves[column] = bool(equations[row] & (1 << variable_count))
    return [(index // n, index % n) for index, move in enumerate(moves) if move]


class LightsOutGame(tk.Toplevel):
    def __init__(self, master, size, board=None, solution=None):
        super().__init__(master)
        self.master = master
        self.protocol("WM_DELETE_WINDOW", self.close_game)
        self.master.game_opened(self)
        self.title(f"Lights Out {size}x{size}")
        self.geometry(f"{size * 58 + 20}x{size * 58 + 100}")
        self.size = size
        if board is None or solution is None:
            board, solution = generate_random_solvable(size)
        self.board = [row[:] for row in board]
        self.solution = solution
        self.solution_used = False
        self.solving = False

        self.buttons = []
        for r in range(size):
            row = []
            for c in range(size):
                btn = tk.Button(
                    self,
                    width=5,
                    height=2,
                    font=("Arial", 12, "bold"),
                    command=lambda r=r, c=c: self.click(r, c)
                )
                btn.grid(row=r, column=c)
                row.append(btn)
            self.buttons.append(row)

        self.update_board()
        self.solution_button = tk.Button(
            self,
            text="Show Solution",
            font=("Arial", 14),
            command=self.show_solution
        )
        self.solution_button.grid(row=size, column=0, columnspan=size, pady=12)
        self.status_label = tk.Label(self, text="", font=("Arial", 12))
        self.status_label.grid(row=size + 1, column=0, columnspan=size, pady=(0, 8))
        self.exit_button = tk.Button(
            self, text="Exit", font=("Arial", 12), command=self.close_game
        )
        self.exit_button.grid(row=size + 2, column=0, columnspan=size, pady=(0, 8))

    def close_game(self):
        self.master.game_closed(self)
        self.destroy()

    def click(self, r, c):
        if self.solving:
            return
        if not self.solution_used:
            self.solution_used = True
            self.fade_solution_button()
        apply_move(self.board, r, c)
        self.update_board()
        if all(cell for row in self.board for cell in row):
            self.win_message()

    def fade_solution_button(self, step=0):
        colors = ["#000000", "#333333", "#666666", "#999999", "#cccccc"]
        if step < len(colors):
            self.solution_button.configure(fg=colors[step])
            self.after(80, lambda: self.fade_solution_button(step + 1))
        else:
            self.solution_button.grid_remove()

    def show_solution(self):
        if self.solution_used or self.solving:
            return
        self.solution_used = True
        self.solving = True
        self.solution_button.configure(state=tk.DISABLED, text="Showing Solution...")
        for row in self.buttons:
            for button in row:
                button.configure(state=tk.DISABLED)
        self.reveal_next_move(0)

    def reveal_next_move(self, move_index):
        if move_index >= len(self.solution):
            self.solving = False
            self.solution_button.configure(text="Solution Shown")
            self.win_message()
            return

        r, c = self.solution[move_index]
        apply_move(self.board, r, c)
        self.update_board()
        self.fade_solution_move(r, c)
        self.after(1000, lambda: self.reveal_next_move(move_index + 1))

    def fade_solution_move(self, r, c, step=0):
        colors = ["#00ff00", "#66dd66", "#99bb66", "#bbbb55"]
        if step < len(colors):
            self.buttons[r][c].configure(bg=colors[step])
            self.after(75, lambda: self.fade_solution_move(r, c, step + 1))
        else:
            color = "yellow" if self.board[r][c] else "black"
            self.buttons[r][c].configure(bg=color)

    def update_board(self):
        for r in range(self.size):
            for c in range(self.size):
                color = "yellow" if self.board[r][c] else "black"
                self.buttons[r][c].configure(bg=color)

    def win_message(self):
        if getattr(self, "won", False):
            return
        self.won = True
        self.show_status("Puzzle Solved!")

    def show_status(self, message):
        self.status_label.configure(text=message, fg="#777777")
        self.fade_status(0)

    def fade_status(self, step):
        colors = ["#777777", "#888888", "#999999", "#aaaaaa", "#bbbbbb", "#cccccc"]
        if step < len(colors):
            self.status_label.configure(fg=colors[step])
            self.after(180, lambda: self.fade_status(step + 1))
        else:
            self.status_label.configure(text="")


class SetupWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lights Out Setup")
        self.geometry("420x320")
        self.custom_mode = False
        self.custom_buttons = []
        self.active_games = set()

        tk.Label(self, text="Select Difficulty (Board Size):",
                 font=("Arial", 14)).pack(pady=10)

        self.size_var = tk.IntVar(value=5)

        self.scale = tk.Scale(
            self,
            from_=4,
            to=7,
            orient=tk.HORIZONTAL,
            variable=self.size_var,
            font=("Arial", 12),
            length=200,
            command=self.size_changed
        )
        self.scale.pack(pady=10)

        mode_frame = tk.Frame(self)
        mode_frame.pack(pady=8)
        self.random_button = tk.Button(
            mode_frame, text="Random", font=("Arial", 12),
            command=self.start_random_game
        )
        self.random_button.pack(side=tk.LEFT, padx=5)
        self.custom_button = tk.Button(
            mode_frame, text="Custom Made", font=("Arial", 12),
            command=self.show_custom_board
        )
        self.custom_button.pack(side=tk.LEFT, padx=5)

        self.custom_frame = tk.Frame(self)
        self.start_button = tk.Button(
            self, text="Start Game", font=("Arial", 14),
            command=self.start_game
        )
        self.warning_label = tk.Label(self, text="", font=("Arial", 11))
        self.exit_button = tk.Button(
            self, text="Exit", font=("Arial", 12), command=self.destroy
        )
        self.exit_button.pack(pady=8)

    def start_random_game(self):
        self.custom_mode = False
        size = self.size_var.get()
        LightsOutGame(self, size)
        self.disable_setup_controls()

    def show_custom_board(self):
        self.custom_mode = True
        self.custom_frame.pack(pady=5)
        self.start_button.pack(pady=8)
        self.warning_label.pack()
        self.build_custom_board()

    def size_changed(self, value):
        if self.custom_mode:
            self.build_custom_board()

    def build_custom_board(self):
        for child in self.custom_frame.winfo_children():
            child.destroy()
        size = self.size_var.get()
        self.resize_for_custom_board(size)
        self.custom_buttons = []
        for r in range(size):
            row = []
            for c in range(size):
                button = tk.Button(
                    self.custom_frame, width=3, height=1, bg="black",
                    command=lambda r=r, c=c: self.toggle_custom_light(r, c)
                )
                button.grid(row=r, column=c)
                row.append(button)
            self.custom_buttons.append(row)

    def resize_for_custom_board(self, size):
        width = max(460, size * 38 + 120)
        height = max(400, size * 34 + 250)
        self.geometry(f"{width}x{height}")

    def toggle_custom_light(self, r, c):
        button = self.custom_buttons[r][c]
        button.configure(bg="black" if button.cget("bg") == "yellow" else "yellow")

    def start_game(self):
        if not self.custom_mode:
            self.start_random_game()
            return
        size = self.size_var.get()
        board = [
            [button.cget("bg") == "yellow" for button in row]
            for row in self.custom_buttons
        ]
        solution = solve_board(board)
        if solution is None:
            self.show_warning("That starting board cannot be solved.")
            return
        LightsOutGame(self, size, board, solution)
        self.disable_setup_controls()

    def disable_setup_controls(self):
        controls = [self.scale, self.random_button, self.custom_button, self.start_button]
        for control in controls:
            control.configure(state=tk.DISABLED)
        for row in self.custom_buttons:
            for button in row:
                button.configure(state=tk.DISABLED)

    def game_opened(self, game):
        self.active_games.add(game)

    def game_closed(self, game):
        self.active_games.discard(game)
        if not self.active_games:
            controls = [self.scale, self.random_button, self.custom_button, self.start_button]
            for control in controls:
                control.configure(state=tk.NORMAL)
            for row in self.custom_buttons:
                for button in row:
                    button.configure(state=tk.NORMAL)

    def show_warning(self, message, step=0):
        colors = ["#ff0000", "#ff3333", "#ff6666", "#ff9999", "#ffcccc"]
        self.warning_label.configure(text=message, fg=colors[step])
        if step + 1 < len(colors):
            self.after(120, lambda: self.show_warning(message, step + 1))
        else:
            self.after(500, lambda: self.warning_label.configure(text=""))


if __name__ == "__main__":
    SetupWindow().mainloop()
