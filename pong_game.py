import random
import time
import tkinter as tk


class PongGame:
    def __init__(self, window: tk.Misc, on_exit=None):
        self.window = window
        self.on_exit = on_exit
        self.window.title("Neon Pong")
        self.window.resizable(False, False)
        self.width = 800
        self.height = 520
        self.canvas = tk.Canvas(window, width=self.width, height=self.height,
                                bg="#091827", highlightthickness=0)
        self.canvas.pack()
        self.running = False
        self.paused = False
        self.closed = False
        self.game_over = False
        self.score_left = 0
        self.score_right = 0
        self.paddle_left = 210
        self.paddle_right = 210
        self.ball_x = 400
        self.ball_y = 260
        angle = random.choice([-1, 1]) * random.uniform(0.45, 0.75)
        self.ball_vx = 280 * angle
        self.ball_vy = random.choice([-1, 1]) * 220
        self.last_time = time.perf_counter()
        self.create_scene()

        window.bind("<w>", lambda e: self.move_left(-55))
        window.bind("<s>", lambda e: self.move_left(55))
        window.bind("<Up>", lambda e: self.move_left(-55))
        window.bind("<Down>", lambda e: self.move_left(55))
        window.bind("<space>", lambda e: self.toggle_start())
        window.bind("<p>", lambda e: self.toggle_pause())
        window.bind("<r>", lambda e: self.restart())
        window.bind("<Escape>", lambda e: self.exit_game())
        window.bind("<Motion>", lambda e: self.move_mouse(e.y))
        window.protocol("WM_DELETE_WINDOW", self.exit_game)
        self.loop()

    def create_scene(self):
        self.canvas.create_rectangle(0, 0, self.width, self.height,
                                     fill="#091827", outline="")
        for y in range(20, self.height, 30):
            self.canvas.create_rectangle(398, y, 402, y + 16,
                                         fill="#31566f", outline="")
        self.left = self.canvas.create_rectangle(24, self.paddle_left - 55,
                                                 38, self.paddle_left + 55,
                                                 fill="#63d6b2", outline="")
        self.right = self.canvas.create_rectangle(762, self.paddle_right - 55,
                                                  776, self.paddle_right + 55,
                                                  fill="#ff8b8b", outline="")
        self.ball = self.canvas.create_oval(388, 248, 412, 272,
                                            fill="#fff3ae", outline="")
        self.score = self.canvas.create_text(400, 38, text="0   —   0",
                                             fill="white", font=("Arial", 28, "bold"))
        self.menu = self.canvas.create_rectangle(220, 170, 580, 390,
                                                 fill="#10263a", outline="#4d8298", width=3)
        self.menu_title = self.canvas.create_text(400, 220, text="NEON PONG",
                                                  fill="white", font=("Arial", 32, "bold"))
        self.menu_hint = self.canvas.create_text(400, 275,
                                                 text="W/S or Up/Down • Mouse paddle",
                                                 fill="#a9c9cf", font=("Arial", 13, "bold"))
        self.menu_start = self.canvas.create_text(400, 325,
                                                  text="Press SPACE to start",
                                                  fill="#8fe4c4", font=("Arial", 15, "bold"))
        self.menu_exit = self.canvas.create_text(400, 360,
                                                 text="Escape — return to arcade",
                                                 fill="#a9c9cf", font=("Arial", 12))

    def toggle_start(self):
        if self.game_over:
            self.restart()
            return
        if not self.running:
            self.running = True
            for item in (self.menu, self.menu_title, self.menu_hint,
                         self.menu_start, self.menu_exit):
                self.canvas.delete(item)

    def toggle_pause(self):
        if not self.running:
            return
        self.paused = not self.paused
        if self.paused:
            self.pause_text = self.canvas.create_text(400, 260, text="PAUSED",
                                                       fill="white", font=("Arial", 30, "bold"))
        elif hasattr(self, "pause_text"):
            self.canvas.delete(self.pause_text)

    def move_left(self, amount):
        self.paddle_left = max(55, min(465, self.paddle_left + amount))

    def move_mouse(self, y):
        if self.running:
            self.paddle_left = max(55, min(465, y))

    def restart(self):
        self.canvas.delete("all")
        self.running = True
        self.paused = False
        self.game_over = False
        self.score_left = 0
        self.score_right = 0
        self.paddle_left = 210
        self.paddle_right = 210
        self.ball_x = 400
        self.ball_y = 260
        self.ball_vx = random.choice([-1, 1]) * 280
        self.ball_vy = random.choice([-1, 1]) * 220
        self.create_scene()
        for item in (self.menu, self.menu_title, self.menu_hint,
                     self.menu_start, self.menu_exit):
            self.canvas.delete(item)

    def reset_ball(self, direction):
        self.ball_x = 400
        self.ball_y = 260
        self.ball_vx = direction * 280
        self.ball_vy = random.choice([-1, 1]) * 220

    def loop(self):
        if self.closed:
            return
        now = time.perf_counter()
        dt = min(now - self.last_time, 0.035)
        self.last_time = now

        if self.running and not self.paused:
            self.update(dt)

        self.window.after(16, self.loop)

    def update(self, dt):
        dy_left = self.paddle_left - 210
        self.paddle_left = max(55, min(465, 210 + dy_left))

        self.canvas.move(self.left, 0, self.paddle_left - self.get_center(self.left))
        self.canvas.move(self.right, 0, self.paddle_right - self.get_center(self.right))

        target = self.ball_y - 55
        ai_speed = 145 * dt
        if abs(self.paddle_right - target) > ai_speed:
            self.paddle_right += ai_speed if self.paddle_right < target else -ai_speed
        self.canvas.move(self.right, 0, self.paddle_right - self.get_center(self.right))

        self.ball_x += self.ball_vx * dt
        self.ball_y += self.ball_vy * dt

        if self.ball_y <= 12 or self.ball_y >= self.height - 12:
            self.ball_vy *= -1

        if (self.ball_x <= 38 and
                abs(self.ball_y - self.paddle_left) <= 58):
            self.ball_vx = abs(self.ball_vx) + 8
            self.ball_x = 39
        if (self.ball_x >= 762 and
                abs(self.ball_y - self.paddle_right) <= 58):
            self.ball_vx = -abs(self.ball_vx) - 8
            self.ball_x = 761

        if self.ball_x < 0:
            self.score_right += 1
            self.reset_ball(1)
        elif self.ball_x > self.width:
            self.score_left += 1
            self.reset_ball(-1)

        self.canvas.itemconfigure(self.score, text=f"{self.score_left}   —   {self.score_right}")
        self.canvas.coords(self.ball, self.ball_x - 12, self.ball_y - 12,
                           self.ball_x + 12, self.ball_y + 12)

        if self.score_left >= 10 or self.score_right >= 10:
            self.end_game()

    def get_center(self, item):
        box = self.canvas.coords(item)
        if len(box) >= 4:
            return (box[1] + box[3]) / 2
        return 0

    def end_game(self):
        self.running = False
        self.game_over = True
        winner = "You win!" if self.score_left > self.score_right else "Computer wins"
        self.canvas.create_rectangle(220, 180, 580, 390,
                                     fill="#10263a", outline="#4d8298", width=3)
        self.canvas.create_text(400, 240, text=winner, fill="#ffd166",
                                font=("Arial", 28, "bold"))
        self.canvas.create_text(400, 300,
                                text=f"{self.score_left}   —   {self.score_right}",
                                fill="white", font=("Arial", 22, "bold"))
        self.canvas.create_text(400, 350, text="Press R or SPACE to restart",
                                fill="#a9c9cf", font=("Arial", 13, "bold"))

    def exit_game(self):
        self.closed = True
        self.running = False
        self.window.destroy()
        if self.on_exit:
            self.on_exit()


def run_game(window, on_exit=None):
    return PongGame(window, on_exit)
