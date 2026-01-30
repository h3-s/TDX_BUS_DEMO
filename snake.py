import tkinter as tk
import random

SIZE = 24
GRID = 20

DIFFICULTY_CONFIG = {
    "簡單": {"delay": 130, "apples": 1},
    "中等": {"delay": 90, "apples": 2},
    "困難": {"delay": 60, "apples": 3},
}

SNAKE_HEAD_COLOR = "#4CAF50"
SNAKE_BODY_COLOR = "#A5D6A7"
SNAKE_BORDER_COLOR = "#2E7D32"
APPLE_COLOR = "#FF5252"
APPLE_DETAIL_COLOR = "#C62828"
APPLE_STEM_COLOR = "#795548"
BG_COLOR = "#F1F8E9"
FRAME_COLOR = "#8D6E63"

class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.canvas = tk.Canvas(root, width=SIZE*GRID+16, height=SIZE*GRID+16, bg=FRAME_COLOR, highlightthickness=0)
        self.canvas.pack()
        self.state = 'INIT'  # INIT, RUNNING, GAMEOVER
        self.difficulty = "簡單"
        self.delay = DIFFICULTY_CONFIG[self.difficulty]["delay"]
        self.apple_count = DIFFICULTY_CONFIG[self.difficulty]["apples"]
        self.root.bind('<Key>', self.on_key)
        # 難度選擇
        self.diff_var = tk.StringVar(value=self.difficulty)
        self.diff_menu = tk.OptionMenu(root, self.diff_var, *DIFFICULTY_CONFIG.keys(), command=self.set_difficulty)
        self.diff_menu.config(font=('Arial', 12))
        self.diff_menu.place(x=SIZE*GRID//2-60, y=SIZE*GRID//2+40, width=120, height=30)
        # 開始按鈕
        self.start_button = tk.Button(root, text="開始遊戲", font=('Arial', 16, 'bold'), command=self.start_game, bg="#81C784", fg="#222")
        self.start_button.place(x=SIZE*GRID//2-60, y=SIZE*GRID//2-30, width=120, height=50)
        self.draw_init_screen()

    def set_difficulty(self, value):
        self.difficulty = value
        self.delay = DIFFICULTY_CONFIG[self.difficulty]["delay"]
        self.apple_count = DIFFICULTY_CONFIG[self.difficulty]["apples"]

    def start_game(self):
        self.state = 'RUNNING'
        self.start_button.place_forget()
        self.diff_menu.place_forget()
        self.reset()
        self.loop()

    def reset(self):
        self.snake = [(GRID//2, GRID//2)]
        self.direction = ''
        self.foods = []
        self.score = 0
        self.running = True
        # 產生多個蘋果
        for _ in range(self.apple_count):
            self.foods.append(self.random_food())
        self.canvas.delete('all')
        self.draw()

    def random_food(self):
        while True:
            pos = (random.randint(0, GRID-1), random.randint(0, GRID-1))
            if pos not in self.snake and pos not in self.foods:
                return pos

    def on_key(self, event):
        if self.state == 'RUNNING':
            key = event.keysym
            if key == 'Up' and self.direction != 'Down':
                self.direction = 'Up'
            elif key == 'Down' and self.direction != 'Up':
                self.direction = 'Down'
            elif key == 'Left' and self.direction != 'Right':
                self.direction = 'Left'
            elif key == 'Right' and self.direction != 'Left':
                self.direction = 'Right'
        elif self.state == 'GAMEOVER':
            if event.keysym in ('r', 'R', 'Return', 'space'):
                self.show_menu()
        elif self.state == 'INIT':
            if event.keysym in ('Return', 'space'):
                self.start_game()

    def loop(self):
        if self.state != 'RUNNING':
            return
        if self.running:
            self.move()
            self.draw()
            self.root.after(self.delay, self.loop)

    def move(self):
        if not self.direction:
            return
        x, y = self.snake[0]
        if self.direction == 'Up':
            y -= 1
        elif self.direction == 'Down':
            y += 1
        elif self.direction == 'Left':
            x -= 1
        elif self.direction == 'Right':
            x += 1
        new_head = (x, y)
        if (x < 0 or x >= GRID or y < 0 or y >= GRID or new_head in self.snake):
            self.running = False
            self.state = 'GAMEOVER'
            self.draw()
            self.show_gameover()
            return
        self.snake.insert(0, new_head)
        ate = False
        for idx, food in enumerate(self.foods):
            if new_head == food:
                self.score += 1
                self.foods[idx] = self.random_food()
                ate = True
                break
        if not ate:
            self.snake.pop()

    def draw(self):
        self.canvas.delete('all')
        # Draw outer frame
        self.canvas.create_rectangle(8, 8, SIZE*GRID+8, SIZE*GRID+8, outline="#5D4037", width=8)
        # Draw grid
        for i in range(GRID):
            self.canvas.create_line(8+i*SIZE, 8, 8+i*SIZE, SIZE*GRID+8, fill="#E0E0E0")
            self.canvas.create_line(8, 8+i*SIZE, SIZE*GRID+8, 8+i*SIZE, fill="#E0E0E0")
        # Draw apples with details
        for fx, fy in self.foods:
            x0, y0 = 8+fx*SIZE, 8+fy*SIZE
            x1, y1 = x0+SIZE, y0+SIZE
            self.canvas.create_oval(x0+4, y0+4, x1-4, y1-2, fill=APPLE_COLOR, outline=APPLE_DETAIL_COLOR, width=2)
            self.canvas.create_oval(x0+8, y0+7, x0+14, y0+13, fill="#FFF", outline="", width=0)
            self.canvas.create_line(x0+SIZE//2, y0+4, x0+SIZE//2, y0-2, fill=APPLE_STEM_COLOR, width=3, capstyle=tk.ROUND)
        # Draw snake
        for i, (x, y) in enumerate(self.snake):
            sx0, sy0 = 8+x*SIZE, 8+y*SIZE
            sx1, sy1 = sx0+SIZE, sy0+SIZE
            if i == 0:
                self.canvas.create_rectangle(sx0+2, sy0+2, sx1-2, sy1-2, fill=SNAKE_HEAD_COLOR, outline=SNAKE_BORDER_COLOR, width=2)
                # Eyes
                if self.direction in ['Left', 'Right']:
                    eyey = sy0 + SIZE//3
                    if self.direction == 'Left':
                        self.canvas.create_oval(sx0+3, eyey, sx0+7, eyey+4, fill="#222")
                        self.canvas.create_oval(sx0+3, eyey+8, sx0+7, eyey+12, fill="#222")
                    else:
                        self.canvas.create_oval(sx1-7, eyey, sx1-3, eyey+4, fill="#222")
                        self.canvas.create_oval(sx1-7, eyey+8, sx1-3, eyey+12, fill="#222")
                else:
                    eyex = sx0 + SIZE//3
                    if self.direction == 'Up':
                        self.canvas.create_oval(eyex, sy0+3, eyex+4, sy0+7, fill="#222")
                        self.canvas.create_oval(eyex+8, sy0+3, eyex+12, sy0+7, fill="#222")
                    else:
                        self.canvas.create_oval(eyex, sy1-7, eyex+4, sy1-3, fill="#222")
                        self.canvas.create_oval(eyex+8, sy1-7, eyex+12, sy1-3, fill="#222")
            else:
                self.canvas.create_rectangle(sx0+3, sy0+3, sx1-3, sy1-3, fill=SNAKE_BODY_COLOR, outline=SNAKE_BORDER_COLOR, width=1)
        # Draw score
        self.canvas.create_text(16, 16, text=f'Score: {self.score}', fill='#388E3C', font=('Arial', 13, 'bold'), anchor='w')

    def show_gameover(self):
        self.canvas.create_rectangle(SIZE*GRID//2-110+8, SIZE*GRID//2-60+8, SIZE*GRID//2+110+8, SIZE*GRID//2+60+8, fill="#FFFDE7", outline="#FF8A65", width=3)
        self.canvas.create_text(SIZE*GRID//2+8, SIZE*GRID//2-30+8, text='Game Over!', fill='#D32F2F', font=('Arial', 22, 'bold'))
        self.canvas.create_text(SIZE*GRID//2+8, SIZE*GRID//2+8, text=f'Score: {self.score}', fill='#388E3C', font=('Arial', 16, 'bold'))
        self.canvas.create_text(SIZE*GRID//2+8, SIZE*GRID//2+38, text='按 Enter / 空白鍵 / R 回主選單', fill='#616161', font=('Arial', 13))

    def draw_init_screen(self):
        self.canvas.delete('all')
        self.canvas.create_rectangle(SIZE*GRID//2-110+8, SIZE*GRID//2-60+8, SIZE*GRID//2+110+8, SIZE*GRID//2+60+8, fill="#FFFDE7", outline="#81C784", width=3)
        self.canvas.create_text(SIZE*GRID//2+8, SIZE*GRID//2-20+8, text='🐍 貪吃蛇 Snake Game', fill='#388E3C', font=('Arial', 20, 'bold'))
        self.canvas.create_text(SIZE*GRID//2+8, SIZE*GRID//2+10+8, text='方向鍵移動，吃蘋果得分', fill='#616161', font=('Arial', 13))
        self.canvas.create_text(SIZE*GRID//2+8, SIZE*GRID//2+35+8, text='選擇難度後按「開始遊戲」或 Enter/空白鍵', fill='#616161', font=('Arial', 12))

    def show_menu(self):
        self.state = 'INIT'
        self.draw_init_screen()
        self.start_button.place(x=SIZE*GRID//2-60, y=SIZE*GRID//2-30, width=120, height=50)
        self.diff_menu.place(x=SIZE*GRID//2-60, y=SIZE*GRID//2+40, width=120, height=30)

if __name__ == '__main__':
    root = tk.Tk()
    root.title('🐍 Snake Game')
    SnakeGame(root)
    root.resizable(False, False)
    root.mainloop()