import json
import random
import tkinter as tk
from pathlib import Path


class SnakeGame:
    def __init__(self, window: tk.Misc, on_exit=None):
        self.window = window
        self.on_exit = on_exit
        self.window.title("Snake")
        self.window.resizable(False, False)
        self.cell = 24
        self.cols = 24
        self.rows = 24
        self.width = self.cell * self.cols
        self.height = self.cell * self.rows
        self.canvas = tk.Canvas(window, width=self.width, height=self.height,
                                bg="#10251f", highlightthickness=0)
        self.canvas.pack()
        self.running = False
        self.paused = False
        self.game_over = False
        self.closed = False
        self.direction = (1, 0)
        self.pending_direction = (1, 0)
        self.score = 0
        self.best = 0
        self.snake = [(5, 12), (4, 12), (3, 12)]
        self.food = (15, 12)
        self.tick_ms = 110
        self.timer_id = None
        self.save_file = Path(__file__).with_name("snake_save.json")
        self.best = self.load_best()
        self.create_overlay()

        window.bind("<Up>", lambda e: self.queue_direction((0, -1)))
        window.bind("<w>", lambda e: self.queue_direction((0, -1)))
        window.bind("<Down>", lambda e: self.queue_direction((0, 1)))
        window.bind("<s>", lambda e: self.queue_direction((0, 1)))
        window.bind("<Left>", lambda e: self.queue_direction((-1, 0)))
        window.bind("<a>", lambda e: self.queue_direction((-1, 0)))
        window.bind("<Right>", lambda e: self.queue_direction((1, 0)))
        window.bind("<d>", lambda e: self.queue_direction((1, 0)))
        window.bind("<space>", lambda e: self.toggle_start())
        window.bind("<p>", lambda e: self.toggle_pause())
        window.bind("<r>", lambda e: self.restart())
        window.bind("<Escape>", lambda e: self.exit_game())
        window.protocol("WM_DELETE_WINDOW", self.exit_game)

    def load_best(self):
        try:
            data = json.loads(self.save_file.read_text(encoding="utf-8"))
            return max(0, int(data.get("best", 0)))
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            return 0

    def save_best(self):
        temporary = self.save_file.with_suffix(".tmp")
        try:
            temporary.write_text(json.dumps({"best": self.best}, indent=2), encoding="utf-8")
            temporary.replace(self.save_file)
        except OSError:
            pass

    def create_overlay(self):
        self.canvas.delete("all")
        self.draw_board()
        self.overlay = self.canvas.create_rectangle(95, 210, 481, 390,
                                                     fill="#18382e", outline="#80bd72", width=3)
        self.overlay_title = self.canvas.create_text(288, 255, text="SNAKE",
                                                       fill="#dff5d9", font=("Arial", 32, "bold"))
        self.overlay_hint = self.canvas.create_text(288, 310,
                                                     text="Press SPACE or click to start",
                                                     fill="#a9cf9d", font=("Arial", 14, "bold"))
        self.overlay_exit = self.canvas.create_text(288, 355,
                                                     text="Escape — return to arcade",
                                                     fill="#a9cf9d", font=("Arial", 12))
        self.canvas.bind("<Button-1>", lambda e: self.toggle_start())

    def draw_board(self):
        self.canvas.create_rectangle(0, 0, self.width, self.height,
                                     fill="#10251f", outline="")
        for row in range(self.rows):
            for col in range(self.cols):
                if (row + col) % 2 == 0:
                    x1 = col * self.cell
                    y1 = row * self.cell
                    self.canvas.create_rectangle(x1, y1, x1 + self.cell, y1 + self.cell,
                                                 fill="#143025", outline="")

    def toggle_start(self):
        if self.game_over:
            self.restart()
        if not self.running:
            self.running = True
            self.game_over = False
            self.paused = False
            self.canvas.delete(self.overlay, self.overlay_title,
                               self.overlay_hint, self.overlay_exit)
            self.schedule_tick()

    def toggle_pause(self):
        if not self.running:
            return
        self.paused = not self.paused
        if self.paused:
            self.pause_item = self.canvas.create_text(288, 288, text="PAUSED",
                                                       fill="white", font=("Arial", 30, "bold"))
        elif hasattr(self, "pause_item"):
            self.canvas.delete(self.pause_item)

    def queue_direction(self, direction):
        cx, cy = self.direction
        nx, ny = direction
        if (cx, cy) != (-nx, -ny):
            self.pending_direction = direction

    def cancel_timer(self):
        if self.timer_id is not None:
            try:
                self.window.after_cancel(self.timer_id)
            except tk.TclError:
                pass
            self.timer_id = None

    def schedule_tick(self):
        if self.closed or not self.running:
            return
        self.cancel_timer()
        self.timer_id = self.window.after(self.tick_ms, self.tick)

    def tick(self):
        self.timer_id = None
        if self.closed:
            return
        if self.running and not self.paused:
            self.direction = self.pending_direction
            hx, hy = self.snake[0]
            dx, dy = self.direction
            new_head = (hx + dx, hy + dy)

            if (new_head[0] < 0 or new_head[0] >= self.cols or
                    new_head[1] < 0 or new_head[1] >= self.rows or
                    new_head in self.snake):
                self.end_game()
                return

            self.snake.insert(0, new_head)
            if new_head == self.food:
                self.score += 1
                if self.score > self.best:
                    self.best = self.score
                    self.save_best()
                self.spawn_food()
                self.tick_ms = max(65, 110 - self.score * 3)
            else:
                self.snake.pop()
            self.draw_game()
        self.schedule_tick()

    def spawn_food(self):
        free = [(col, row) for row in range(self.rows)
                for col in range(self.cols) if (col, row) not in self.snake]
        self.food = random.choice(free) if free else None

    def draw_game(self):
        self.draw_board()
        if self.food:
            fx, fy = self.food
            x1, y1 = fx * self.cell + 5, fy * self.cell + 5
            self.canvas.create_oval(x1, y1, x1 + 14, y1 + 14,
                                    fill="#ff6b6b", outline="#ffd1d1", width=2)
        for index, (col, row) in enumerate(self.snake):
            x1, y1 = col * self.cell + 2, row * self.cell + 2
            color = "#95df72" if index == 0 else "#55b96a"
            self.canvas.create_rectangle(x1, y1, x1 + self.cell - 4,
                                          y1 + self.cell - 4,
                                          fill=color, outline="#d7f0c8")
        self.canvas.create_rectangle(0, 0, self.width, 42,
                                     fill="#10251f", outline="", stipple="gray25")
        self.canvas.create_text(12, 21, text=f"Score {self.score}", anchor="w",
                                fill="#dff5d9", font=("Arial", 13, "bold"))
        self.canvas.create_text(288, 21, text=f"Best {self.best}",
                                fill="#ffd166", font=("Arial", 13, "bold"))
        speed = "FAST" if self.tick_ms <= 75 else "NORMAL"
        self.canvas.create_text(564, 21, text=speed,
                                anchor="e", fill="#a9cf9d", font=("Arial", 11, "bold"))

    def end_game(self):
        self.cancel_timer()
        self.running = False
        self.game_over = True
        self.draw_game()
        self.canvas.create_rectangle(120, 210, 456, 390,
                                     fill="#18382e", outline="#80bd72", width=3)
        self.canvas.create_text(288, 250, text="GAME OVER", fill="#ffd166",
                                font=("Arial", 26, "bold"))
        self.canvas.create_text(288, 300, text=f"Score {self.score}  •  Best {self.best}",
                                fill="white", font=("Arial", 15, "bold"))
        self.canvas.create_text(288, 345, text="Press R or click to restart",
                                fill="#a9cf9d", font=("Arial", 13, "bold"))

    def restart(self):
        self.cancel_timer()
        self.running = False
        self.paused = False
        self.game_over = False
        self.direction = (1, 0)
        self.pending_direction = (1, 0)
        self.score = 0
        self.snake = [(5, 12), (4, 12), (3, 12)]
        self.food = (15, 12)
        self.tick_ms = 110
        self.draw_game()
        self.running = True
        self.canvas.delete(self.overlay, self.overlay_title,
                           self.overlay_hint, self.overlay_exit)
        self.schedule_tick()

    def exit_game(self):
        self.closed = True
        self.cancel_timer()
        self.running = False
        self.window.destroy()
        if self.on_exit:
            self.on_exit()

    def load_best(self):
        try:
            data = json.loads(self.save_file.read_text(encoding="utf-8"))
            return max(0, int(data.get("best", 0)))
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            return 0

    def save_best(self):
        temporary = self.save_file.with_suffix(".tmp")
        try:
            temporary.write_text(json.dumps({"best": self.best}, indent=2), encoding="utf-8")
            temporary.replace(self.save_file)
        except OSError:
            pass


def run_game(window, on_exit=None):
    return SnakeGame(window, on_exit)
