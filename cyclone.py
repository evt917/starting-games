import tkinter as tk
import random
import math

class Game(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Game")
        self.geometry("800x600")
        

        self.square_values = [1,2,5,3,4,6,1,2,3,4,1,6,1,3,1,4,2,3,4,1,2,3,4,0,0,30,0,0,1,2,4,3,5,10,0,3,4,1,7,8,4]
        
        
        self.points = 0
        
      
        self.canvas = tk.Canvas(self, width=600, height=600, bg="white")
        self.canvas.pack(side="left", padx=10)

 
        self.center_x = 300
        self.center_y = 300
        self.radius = 250  
        self.squares = []
        self.labels = []
        angle_step = 2 * math.pi / len(self.square_values)
        for i, value in enumerate(self.square_values):
            angle = i * angle_step
            x = self.center_x + self.radius * math.cos(angle)
            y = self.center_y + self.radius * math.sin(angle)
            square = self.canvas.create_rectangle(
                x - 25, y - 15, x + 25, y + 15, fill="gray", outline="black"
            )
            label = self.canvas.create_text(x, y, text=f"{value}", font=("Arial", 10))
            self.squares.append(square)
            self.labels.append(label)

    
        self.control_panel = tk.Frame(self, width=200)
        self.control_panel.pack(side="right", fill="y", padx=10)

        self.stop_button = tk.Button(self.control_panel, text="Stop", font=("Arial", 12), command=self.stop_light)
        self.stop_button.pack(pady=10)

        self.new_round_button = tk.Button(self.control_panel, text="New Round", font=("Arial", 12), command=self.new_round, state="disabled")
        self.new_round_button.pack(pady=10)

        self.points_label = tk.Label(self.control_panel, text=f"Points: {self.points}", font=("Arial", 12))
        self.points_label.pack(pady=10)

        
        self.current_index = random.randint(0, len(self.square_values) - 1)
        self.running = False
        self.light_speed = 12

        self.start_light()

    def start_light(self):
        self.running = True
        self.move_light()
    
    def move_light(self):
  
        for square in self.squares:
            self.canvas.itemconfig(square, fill="gray")
        
      
        self.canvas.itemconfig(self.squares[self.current_index], fill="yellow")
        
    
        self.current_index = (self.current_index + 1) % len(self.square_values)
        

        if self.running:
            self.after(self.light_speed, self.move_light)
    
    def stop_light(self):
        self.running = False
        current_value = self.square_values[self.current_index]
        

        self.canvas.itemconfig(self.squares[self.current_index], fill="green")
        
   
        self.points += current_value
        self.points_label.config(text=f"Points: {self.points}")
        
     
        self.stop_button.config(state="disabled")
        self.new_round_button.config(state="normal")
        
      
        if current_value == 0:
            print("You hit 0. Keep trying!")
        elif current_value > 0:
            print(f"You earned {current_value}!")
        else:
            print(f"Oh no, you lost {abs(current_value)}!")

    def new_round(self):
        
        self.current_index = random.randint(0, len(self.square_values) - 1)
        self.running = True
        self.stop_button.config(state="normal")
        self.new_round_button.config(state="disabled")
        self.start_light()

if __name__ == "__main__":
    app = Game()
    app.mainloop()
#
