import tkinter as tk
import random

size = 4
cell = 110
pad = 10
steps = 10
delay = 12

root = tk.Tk()
root.title("2048")
score = 0
board = [[0]*size for _ in range(size)]
canvas = tk.Canvas(root, width=size*cell+pad*2, height=size*cell+pad*2, bg="#bbada0", highlightthickness=0)
canvas.grid()
score_label = tk.Label(root, text="Score: 0", font=("Arial", 18))
score_label.grid()

empty_color = "#cdc1b4"
colors = {
    2: "#eee4da", 4: "#ede0c8", 8: "#f2b179", 16: "#f59563",
    32: "#f67c5f", 64: "#f65e3b", 128: "#edcf72", 256: "#edcc61",
    512: "#edc850", 1024: "#edc53f", 2048: "#edc22e"
}

grid = []
for i in range(size):
    row = []
    for j in range(size):
        x = pad + j*cell
        y = pad + i*cell
        r = canvas.create_rectangle(x+5, y+5, x+cell-5, y+cell-5, fill=empty_color, outline="")
        row.append(r)
    grid.append(row)

tiles = {}
moving = False

def coord(i, j):
    return pad + j*cell + 10, pad + i*cell + 10

def spawn():
    empties = [(i, j) for i in range(size) for j in range(size) if board[i][j] == 0]
    if not empties:
        return
    i, j = random.choice(empties)
    board[i][j] = 2 if random.random() < 0.9 else 4
    draw_tile(i, j, board[i][j])

def draw_tile(i, j, v):
    x, y = coord(i, j)
    rect = canvas.create_rectangle(x, y, x+cell-20, y+cell-20, fill=colors.get(v, "#3c3a32"), outline="")
    txt = canvas.create_text(x+cell/2-10, y+cell/2-10, text=str(v), font=("Arial", 28, "bold"))
    tiles[(i, j)] = (rect, txt)

def clear_tiles():
    for (rect, txt) in tiles.values():
        canvas.delete(rect)
        canvas.delete(txt)
    tiles.clear()

def rebuild_tiles():
    clear_tiles()
    for i in range(size):
        for j in range(size):
            v = board[i][j]
            if v:
                draw_tile(i, j, v)

def compress(line):
    new = [v for v in line if v]
    new += [0]*(size-len(new))
    return new

def merge(line):
    global score
    res = line[:]
    i = 0
    while i < size-1:
        if res[i] and res[i] == res[i+1]:
            res[i] *= 2
            score += res[i]
            res[i+1] = 0
            i += 2
        else:
            i += 1
    return res

def can_move():
    for i in range(size):
        for j in range(size):
            if board[i][j] == 0:
                return True
            if j+1 < size and board[i][j] == board[i][j+1]:
                return True
            if i+1 < size and board[i][j] == board[i+1][j]:
                return True
    return False

def build_moves(direction):
    moves = []
    if direction == "Left":
        for i in range(size):
            orig = [board[i][j] for j in range(size)]
            comp = compress(orig)
            merged = merge(comp)
            final = compress(merged)
            srcs = [(i, j) for j in range(size) if orig[j] != 0]
            dsts = [j for j in range(size) if final[j] != 0]
            for k, dst in enumerate(dsts):
                si, sj = srcs[k]
                moves.append(((si, sj), (i, dst)))
    if direction == "Right":
        for i in range(size):
            orig = [board[i][j] for j in range(size)][::-1]
            comp = compress(orig)
            merged = merge(comp)
            final = compress(merged)
            srcs = [(i, size-1-j) for j in range(size) if orig[j] != 0]
            dsts = [size-1-j for j in range(size) if final[j] != 0]
            for k, dst in enumerate(dsts):
                si, sj = srcs[k]
                moves.append(((si, sj), (i, dst)))
    if direction == "Up":
        for j in range(size):
            orig = [board[i][j] for i in range(size)]
            comp = compress(orig)
            merged = merge(comp)
            final = compress(merged)
            srcs = [(i, j) for i in range(size) if orig[i] != 0]
            dsts = [i for i in range(size) if final[i] != 0]
            for k, dst in enumerate(dsts):
                si, sj = srcs[k]
                moves.append(((si, sj), (dst, j)))
    if direction == "Down":
        for j in range(size):
            orig = [board[i][j] for i in range(size)][::-1]
            comp = compress(orig)
            merged = merge(comp)
            final = compress(merged)
            srcs = [(size-1-i, j) for i in range(size) if orig[i] != 0]
            dsts = [size-1-i for i in range(size) if final[i] != 0]
            for k, dst in enumerate(dsts):
                si, sj = srcs[k]
                moves.append(((si, sj), (dst, j)))
    return moves

def apply_move(direction):
    moved = False
    if direction == "Left":
        for i in range(size):
            row = compress(board[i])
            row = merge(row)
            row = compress(row)
            if row != board[i]:
                moved = True
            board[i] = row
    if direction == "Right":
        for i in range(size):
            row = board[i][::-1]
            row = compress(row)
            row = merge(row)
            row = compress(row)
            row = row[::-1]
            if row != board[i]:
                moved = True
            board[i] = row
    if direction == "Up":
        for j in range(size):
            col = [board[i][j] for i in range(size)]
            col = compress(col)
            col = merge(col)
            col = compress(col)
            for i in range(size):
                if board[i][j] != col[i]:
                    moved = True
                board[i][j] = col[i]
    if direction == "Down":
        for j in range(size):
            col = [board[i][j] for i in range(size)][::-1]
            col = compress(col)
            col = merge(col)
            col = compress(col)
            col = col[::-1]
            for i in range(size):
                if board[i][j] != col[i]:
                    moved = True
                board[i][j] = col[i]
    return moved

def find_tile(i, j):
    return tiles.get((i, j))

def animate_moves(moves, done):
    if not moves:
        done()
        return
    mapping = []
    for (si, sj), (ti, tj) in moves:
        item = find_tile(si, sj)
        if item:
            mapping.append((si, sj, ti, tj, item[0], item[1]))
    step = 0
    def step_anim():
        nonlocal step
        if step >= steps:
            for si, sj, ti, tj, rect, txt in mapping:
                canvas.coords(rect, pad+tj*cell+10, pad+ti*cell+10, pad+tj*cell+cell-10, pad+ti*cell+cell-10)
                canvas.coords(txt, pad+tj*cell+cell/2-10, pad+ti*cell+cell/2-10)
            done()
            return
        for si, sj, ti, tj, rect, txt in mapping:
            sx = pad + sj*cell + 10
            sy = pad + si*cell + 10
            tx = pad + tj*cell + 10
            ty = pad + ti*cell + 10
            nx = sx + (tx - sx) * (step+1) / steps
            ny = sy + (ty - sy) * (step+1) / steps
            canvas.coords(rect, nx, ny, nx+cell-20, ny+cell-20)
            canvas.coords(txt, nx+cell/2-10, ny+cell/2-10)
        step += 1
        root.after(delay, step_anim)
    step_anim()

def do_move(direction):
    global moving
    if moving:
        return
    moves = build_moves(direction)
    if not moves:
        return
    moving = True
    def after():
        apply_move(direction)
        clear_tiles()
        rebuild_tiles()
        spawn()
        score_label.config(text=f"Score: {score}")
        if not can_move():
            score_label.config(text=f"Score: {score}  GAME OVER")
        global moving
        moving = False
    animate_moves(moves, after)

def key(e):
    if e.keysym in ("Left","Right","Up","Down"):
        do_move(e.keysym)

root.bind("<Key>", key)

spawn()
spawn()
rebuild_tiles()
score_label.config(text=f"Score: {score}")
root.mainloop()
