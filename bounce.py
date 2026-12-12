from tkinter import *
import random

# Set up the main window and canvas
tk = Tk()
tk.title("Game")
tk.resizable(0, 0)
tk.wm_attributes("-topmost", 1)

canvas = Canvas(tk, width=500, height=400, bd=0, highlightthickness=0)
canvas.pack()
tk.update()

class Paddle:
    def __init__(self, canvas, color):
        self.canvas = canvas
        self.id = canvas.create_rectangle(0, 0, 100, 10, fill=color)
        # Start paddle at position (200, 300)
        self.canvas.move(self.id, 200, 300)
        self.x = 0
        self.canvas_width = self.canvas.winfo_width()
        self.canvas.bind_all('<KeyPress-Left>', self.turn_left)
        self.canvas.bind_all('<KeyPress-Right>', self.turn_right)

    def draw(self):
        self.canvas.move(self.id, self.x, 0)
        pos = self.canvas.coords(self.id)
        if pos[0] < 0:
            self.canvas.move(self.id, -pos[0], 0)
            self.x = 0
        if pos[2] > self.canvas_width:
            self.canvas.move(self.id, self.canvas_width - pos[2], 0)
            self.x = 0

    def turn_left(self, evt):
        self.x = -2

    def turn_right(self, evt):
        self.x = 2
 
class Score:
    def __init__(self, canvas):
        self.canvas = canvas
        self.score = 0
        self.text_id = self.canvas.create_text(450, 20, text="Score: 0", 
                                                 font=("Helvetica", 16), fill="black")

    def increase(self):
        self.score += 1
        self.canvas.itemconfig(self.text_id, text="Score: " + str(self.score))

class Ball:
    def __init__(self, canvas, paddle, score, color):
        self.canvas = canvas
        self.paddle = paddle
        self.score = score
        self.id = canvas.create_oval(10, 10, 25, 25, fill=color)
        self.canvas.move(self.id, 245, 100)
        # Set the initial speed each time a new ball is created.
        starts = [-3, -2, -1, 1, 2, 3]
        random.shuffle(starts)
        self.x = starts[0]
        self.y = -3
        self.canvas_height = self.canvas.winfo_height()
        self.canvas_width = self.canvas.winfo_width()
        self.hit_bottom = False

    def hit_paddle(self, pos):
        paddle_pos = self.canvas.coords(self.paddle.id)
        if pos[2] >= paddle_pos[0] and pos[0] <= paddle_pos[2]:
            if pos[3] >= paddle_pos[1] and pos[3] <= paddle_pos[3]:
                return True
        return False

    def draw(self):
        self.canvas.move(self.id, self.x, self.y)
        pos = self.canvas.coords(self.id)

        # Bounce off the top wall
        if pos[1] <= 0:
            self.y = 3

        # Bottom reached; game over condition
        if pos[3] >= self.canvas_height:
            self.hit_bottom = True

        # Bounce off paddle (only if the ball is moving downward)
        if self.y > 0 and self.hit_paddle(pos):
            self.y = -abs(self.y) * 1.045   
            self.x = self.x * 1.045          
            self.score.increase()

        # Bounce off the left and right walls
        if pos[0] <= 0:
            self.x = abs(self.x)
        if pos[2] >= self.canvas_width:
            self.x = -abs(self.x)

game_started = False

def start_game(event):
    global game_started, ball
    # If the ball has hit the bottom (game over), restart the game.
    if ball.hit_bottom:
        restart_game()
    elif not game_started:
        game_started = True
        canvas.delete(start_text)
        game_loop()

def restart_game():
    global game_started, paddle, score, ball, start_text
    game_started = False
    canvas.delete("all")
    # Create new paddle, score, and ball instances.
    paddle = Paddle(canvas, 'blue')
    score = Score(canvas)
    ball = Ball(canvas, paddle, score, 'red')  # A new Ball resets initial speed.
    start_text = canvas.create_text(250, 200, text="Press SPACE to start",
                                    font=("Helvetica", 24), fill="gray")
    canvas.bind_all('<KeyPress-space>', start_game)

def game_loop():
    if game_started and not ball.hit_bottom:
        ball.draw()
        paddle.draw()
        tk.after(10, game_loop)
    else:
        # Show Game Over message and final score; add a button to Play Again.
        canvas.create_text(250, 150, text="Game Over\nFinal Score: " + str(score.score), 
                           font=("Helvetica", 24), fill="red")
        play_again_button = Button(tk, text="Play Again", command=restart_game)
        canvas.create_window(250, 250, window=play_again_button)

# Initial start-up: show the start prompt and bind SPACE to start the game.
start_text = canvas.create_text(250, 200, text="Press SPACE to start",
                                font=("Helvetica", 24), fill="gray")
canvas.bind_all('<KeyPress-space>', start_game)

paddle = Paddle(canvas, 'blue')
score = Score(canvas)
ball = Ball(canvas, paddle, score, 'red')

tk.mainloop()
