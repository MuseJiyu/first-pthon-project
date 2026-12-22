import json
import random
import time
import tkinter as tk
from pathlib import Path


WIDTH = 480
HEIGHT = 640
GROUND_Y = 560
SAVE_FILE = Path(__file__).with_name("sky_hopper_save.json")


class SkyHopper:
    def __init__(self, root: tk.Tk, on_exit=None) -> None:
        self.root = root
        self.on_exit = on_exit
        self.root.title("Sky Hopper")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#70c5ce", highlightthickness=0)
        self.canvas.pack()

        self.running = False
        self.paused = False
        self.game_over = False
        self.closed = False
        self.score = 0
        self.best_score = 0
        self.difficulty = "Relaxed"
        self.sound_enabled = True
        self.reduced_motion = False

        self.load_save()
        self.reset_state()
        self.create_world()
        self.create_bird()
        self.create_ground()
        self.create_hud()
        self.show_start_menu()

        self.canvas.bind("<Button-1>", lambda event: self.handle_press())
        self.root.bind("<space>", lambda event: self.handle_press())
        self.root.bind("<Up>", lambda event: self.handle_press())
        self.root.bind("<p>", lambda event: self.toggle_pause())
        self.root.bind("<Escape>", lambda event: self.toggle_pause())
        self.root.bind("<r>", lambda event: self.restart_key())
        self.root.bind("<d>", lambda event: self.change_difficulty())
        self.root.protocol("WM_DELETE_WINDOW", self.close_game)

        self.last_time = time.perf_counter()
        self.loop()

    def load_save(self) -> None:
        try:
            data = json.loads(SAVE_FILE.read_text(encoding="utf-8"))
            self.best_score = max(0, int(data.get("best_score", 0)))
            self.difficulty = str(data.get("difficulty", "Relaxed"))
            if self.difficulty not in ("Relaxed", "Classic", "Challenge"):
                self.difficulty = "Relaxed"
            self.sound_enabled = bool(data.get("sound_enabled", True))
            self.reduced_motion = bool(data.get("reduced_motion", False))
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            pass

    def save(self) -> None:
        temporary = SAVE_FILE.with_suffix(".tmp")
        try:
            temporary.write_text(json.dumps({
                "best_score": self.best_score,
                "difficulty": self.difficulty,
                "sound_enabled": self.sound_enabled,
                "reduced_motion": self.reduced_motion,
            }, indent=2), encoding="utf-8")
            temporary.replace(SAVE_FILE)
        except OSError:
            pass

    def reset_state(self) -> None:
        self.bird_x = 108
        self.bird_y = 320
        self.bird_velocity = 0.0
        self.bird_tilt = 0.0
        self.pipes: list[dict[str, object]] = []
        self.particles: list[dict[str, object]] = []
        self.ground_offset = 0.0
        self.score = 0

    def create_world(self) -> None:
        self.canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="#70c5ce", outline="")

        # Sun and subtle glow
        self.canvas.create_oval(390, 42, 446, 98, fill="#fff0a6", outline="", tags="sun")

        # Three independent parallax mountain/hill bands
        self.far_hills = self.make_hill_band(-120, 470, "#77aaa3", 150, 100)
        self.near_hills = self.make_hill_band(-40, 505, "#5f9b70", 125, 115)

        self.clouds: list[dict[str, object]] = []
        for x, y, scale, speed in [(55, 105, 1.0, 9), (330, 145, 0.8, 7),
                                   (185, 225, 0.62, 5), (430, 82, 0.72, 11)]:
            parts = []
            radius = 18 * scale
            parts.append(self.canvas.create_oval(x - 32 * scale, y - 12 * scale,
                                                  x + 32 * scale, y + 18 * scale,
                                                  fill="#eefcff", outline=""))
            parts.append(self.canvas.create_oval(x - 18 * scale, y - 28 * scale,
                                                  x + 12 * scale, y + 4 * scale,
                                                  fill="#f7ffff", outline=""))
            parts.append(self.canvas.create_oval(x + 4 * scale, y - 22 * scale,
                                                  x + 38 * scale, y + 10 * scale,
                                                  fill="#f7ffff", outline=""))
            self.clouds.append({"parts": parts, "speed": speed, "radius": radius})

        self.birds_in_distance: list[int] = []
        for x, y in [(65, 195), (95, 205), (360, 275)]:
            item = self.canvas.create_line(x, y, x + 8, y - 5, x + 16, y,
                                            fill="#87aaa8", width=2)
            self.birds_in_distance.append(item)

    def make_hill_band(self, start_x: int, base_y: int, color: str,
                       spacing: int, height: int) -> list[int]:
        items = []
        x = start_x
        while x < WIDTH + spacing:
            points = [x - spacing, base_y,
                      x - spacing / 2, base_y - height,
                      x, base_y,
                      x + spacing / 2, base_y - height * 0.72,
                      x + spacing, base_y,
                      x - spacing, base_y]
            items.append(self.canvas.create_polygon(points, fill=color, outline=""))
            x += spacing
        return items

    def create_bird(self) -> None:
        self.bird_group: list[int] = []
        self.bird = self.canvas.create_oval(self.bird_x - 18, self.bird_y - 18,
                                            self.bird_x + 18, self.bird_y + 18,
                                            fill="#ffd64a", outline="#d69c17", width=3)
        self.wing = self.canvas.create_oval(self.bird_x - 14, self.bird_y + 2,
                                            self.bird_x + 8, self.bird_y + 14,
                                            fill="#f3b43c", outline="#d69c17")
        self.eye = self.canvas.create_oval(self.bird_x + 8, self.bird_y - 10,
                                           self.bird_x + 16, self.bird_y - 2,
                                           fill="white", outline="")
        self.pupil = self.canvas.create_oval(self.bird_x + 12, self.bird_y - 8,
                                             self.bird_x + 16, self.bird_y - 4,
                                             fill="#263238", outline="")
        self.beak = self.canvas.create_polygon(self.bird_x + 16, self.bird_y - 5,
                                               self.bird_x + 34, self.bird_y,
                                               self.bird_x + 16, self.bird_y + 7,
                                               fill="#ff8a24", outline="#b85a18")
        self.bird_group = [self.bird, self.wing, self.eye, self.pupil, self.beak]

    def create_ground(self) -> None:
        self.ground = self.canvas.create_rectangle(0, GROUND_Y, WIDTH, HEIGHT,
                                                   fill="#78c850", outline="#559944", width=3)
        self.ground_marks: list[int] = []
        for x in range(-30, WIDTH + 60, 30):
            mark = self.canvas.create_rectangle(x, GROUND_Y, x + 18, GROUND_Y + 12,
                                                fill="#a2db67", outline="")
            self.ground_marks.append(mark)

        self.canvas.create_rectangle(0, GROUND_Y + 12, WIDTH, HEIGHT,
                                     fill="#a77b4d", outline="")

    def create_hud(self) -> None:
        self.score_text = self.canvas.create_text(WIDTH // 2, 42, text="0",
                                                  fill="white", font=("Arial", 32, "bold"),
                                                  state="hidden")
        self.difficulty_text = self.canvas.create_text(WIDTH - 12, 18,
                                                       text=f"{self.difficulty}",
                                                       anchor="ne", fill="#d9f4ef",
                                                       font=("Arial", 11, "bold"),
                                                       state="hidden")

    def show_start_menu(self) -> None:
        self.menu_items: list[int] = []
        shadow = self.canvas.create_rectangle(72, 188, 408, 408,
                                              fill="#4f8790", outline="", stipple="gray50")
        panel = self.canvas.create_rectangle(64, 180, 416, 400,
                                             fill="#fff8dc", outline="#c69c55", width=4)
        title = self.canvas.create_text(WIDTH // 2, 220, text="SKY HOPPER",
                                        fill="#315866", font=("Arial", 34, "bold"))
        subtitle = self.canvas.create_text(WIDTH // 2, 265,
                                           text="A calmer flight", fill="#6f7d82",
                                           font=("Arial", 15))
        play = self.canvas.create_rectangle(120, 300, 360, 350, fill="#55ad46",
                                            outline="#36772b", width=3)
        play_text = self.canvas.create_text(WIDTH // 2, 325, text="START FLIGHT",
                                            fill="white", font=("Arial", 16, "bold"))
        difficulty = self.canvas.create_text(WIDTH // 2, 377,
                                             text=f"Difficulty: {self.difficulty}  •  D to change • P to pause",
                                             fill="#6f7d82", font=("Arial", 11, "bold"))
        self.menu_items = [shadow, panel, title, subtitle, play, play_text, difficulty]

    def clear_menu(self) -> None:
        for item in getattr(self, "menu_items", []):
            self.canvas.delete(item)
        self.menu_items = []

    def handle_press(self) -> None:
        if self.paused:
            self.toggle_pause()
            return
        if self.game_over:
            self.restart()
            self.start_game()
            return
        if not self.running:
            self.start_game()
            return
        self.flap()

    def flap(self) -> None:
        impulse = {"Relaxed": -180, "Classic": -195, "Challenge": -210}[self.difficulty]
        self.bird_velocity = impulse
        self.spawn_feathers(3)

    def start_game(self) -> None:
        self.clear_menu()
        self.running = True
        self.game_over = False
        self.paused = False
        self.reset_score_and_pipes()
        self.flap()
        self.canvas.itemconfigure(self.score_text, state="normal", text="0")
        self.canvas.itemconfigure(self.difficulty_text, state="normal")

    def reset_score_and_pipes(self) -> None:
        self.score = 0
        self.move_bird_to(320)
        self.bird_velocity = 0.0
        for pipe in self.pipes:
            for name in ("top", "bottom", "top_lip", "bottom_lip"):
                self.canvas.delete(pipe[name])
        self.pipes = []
        self.spawn_pipe()

    def move_bird_to(self, y: float) -> None:
        old_y = self.bird_y
        self.bird_y = y
        distance = y - old_y
        if distance:
            for item in getattr(self, "bird_group", []):
                self.canvas.move(item, 0, distance)

    def change_difficulty(self, event=None) -> None:
        if self.running:
            return
        self.cycle_difficulty()
        for item in getattr(self, "menu_items", []):
            self.canvas.delete(item)
        self.menu_items = []
        self.show_start_menu()

    def cycle_difficulty(self) -> None:
        names = ["Relaxed", "Classic", "Challenge"]
        self.difficulty = names[(names.index(self.difficulty) + 1) % len(names)]
        self.save()

    def toggle_pause(self) -> None:
        if not self.running:
            return
        self.paused = not self.paused
        if self.paused:
            panel = self.canvas.create_rectangle(92, 250, 388, 390,
                                                 fill="#fff8dc", outline="#c69c55", width=4)
            title = self.canvas.create_text(WIDTH // 2, 290, text="PAUSED",
                                            fill="#315866", font=("Arial", 26, "bold"))
            hint = self.canvas.create_text(WIDTH // 2, 335, text="Press P or Esc to resume",
                                           fill="#6f7d82", font=("Arial", 13, "bold"))
            self.pause_items = [panel, title, hint]
        else:
            for item in getattr(self, "pause_items", []):
                self.canvas.delete(item)
            self.pause_items = []

    def restart(self, event=None) -> None:
        if not self.game_over:
            return
        self.running = False
        self.paused = False
        self.game_over = False
        self.canvas.delete("all")
        self.reset_state()
        self.create_world()
        self.create_bird()
        self.create_ground()
        self.create_hud()
        self.canvas.itemconfigure(self.score_text, state="hidden")
        self.show_start_menu()

    def restart_key(self, event=None) -> None:
        if self.game_over:
            self.restart()
            self.start_game()
        elif not self.running:
            self.start_game()

    def close_game(self) -> None:
        self.closed = True
        self.running = False
        self.save()
        self.root.destroy()
        if self.on_exit:
            self.on_exit()

    def spawn_feathers(self, count: int) -> None:
        if self.reduced_motion:
            return
        for _ in range(count):
            item = self.canvas.create_oval(self.bird_x - 20, self.bird_y + 8,
                                           self.bird_x - 12, self.bird_y + 16,
                                           fill="#f3c95d", outline="")
            self.particles.append({"item": item, "x": self.bird_x - 16,
                                   "y": self.bird_y + 12,
                                   "vx": random.uniform(-38, -10),
                                   "vy": random.uniform(-18, 20),
                                   "life": random.uniform(0.35, 0.65)})

    def update_particles(self, dt: float) -> None:
        alive = []
        for particle in self.particles:
            particle["life"] = float(particle["life"]) - dt
            if float(particle["life"]) <= 0:
                self.canvas.delete(int(particle["item"]))
                continue
            particle["x"] = float(particle["x"])
            particle["y"] = float(particle["y"])
            particle["x"] += float(particle["vx"]) * dt
            particle["y"] += float(particle["vy"]) * dt
            particle["vy"] = float(particle["vy"]) + 35 * dt
            self.canvas.move(int(particle["item"]),
                             float(particle["vx"]) * dt,
                             float(particle["vy"] ) * dt)
            alive.append(particle)
        self.particles = alive

    def bird_hitbox(self) -> tuple[float, float, float, float]:
        pad_x = 7
        pad_y = 7
        return (self.bird_x - 18 + pad_x, self.bird_y - 18 + pad_y,
                self.bird_x + 18 - pad_x, self.bird_y + 18 - pad_y)

    def hit_pipe(self) -> bool:
        bx1, by1, bx2, by2 = self.bird_hitbox()
        for pipe in self.pipes:
            for name in ("top", "bottom", "top_lip", "bottom_lip"):
                box = self.canvas.bbox(pipe[name])
                if box and bx1 < box[2] and bx2 > box[0] and by1 < box[3] and by2 > box[1]:
                    return True
        return False

    def move_parallax(self, dt: float) -> None:
        pipe_speed_factor = 1.0 if self.running and not self.paused else 0.35

        for hill in self.far_hills:
            self.canvas.move(hill, -9 * dt * pipe_speed_factor, 0)
        for hill in self.near_hills:
            self.canvas.move(hill, -18 * dt * pipe_speed_factor, 0)

        for hill in self.far_hills:
            box = self.canvas.bbox(hill)
            if box and box[2] < -100:
                self.canvas.move(hill, WIDTH + 300, 0)

        for hill in self.near_hills:
            box = self.canvas.bbox(hill)
            if box and box[2] < -100:
                self.canvas.move(hill, WIDTH + 280, 0)

        for cloud in self.clouds:
            speed = float(cloud["speed"])
            for part in cloud["parts"]:
                self.canvas.move(part, -speed * dt * pipe_speed_factor, 0)
                box = self.canvas.bbox(part)
                if box and box[2] < -30:
                    self.canvas.move(part, WIDTH + 90, 0)

        for item in self.birds_in_distance:
            self.canvas.move(item, -6 * dt * pipe_speed_factor, 0)
            box = self.canvas.bbox(item)
            if box and box[2] < -20:
                self.canvas.move(item, WIDTH + 100, 0)

    def move_ground(self, dt: float) -> None:
        speed = 55 * dt if self.running and not self.paused else 12 * dt
        self.ground_offset = (self.ground_offset + speed) % 30
        for mark in self.ground_marks:
            self.canvas.move(mark, -speed, 0)
            box = self.canvas.bbox(mark)
            if box and box[2] < 0:
                self.canvas.move(mark, WIDTH + 60, 0)

    def update_pipes(self, dt: float) -> None:
        if not self.running or self.paused:
            return
        speed = {"Relaxed": 72, "Classic": 88, "Challenge": 102}[self.difficulty]
        remove = []
        for pipe in self.pipes:
            distance = speed * dt
            pipe["x"] = float(pipe["x"]) - distance
            for name in ("top", "bottom", "top_lip", "bottom_lip"):
                self.canvas.move(pipe[name], -distance, 0)

            if float(pipe["x"]) < self.bird_x and not bool(pipe["scored"]):
                pipe["scored"] = True
                self.score += 1
                self.best_score = max(self.best_score, self.score)
                self.canvas.itemconfigure(self.score_text, text=str(self.score))
                self.save()

            if float(pipe["x"]) < -90:
                remove.append(pipe)

        for pipe in remove:
            for name in ("top", "bottom", "top_lip", "bottom_lip"):
                self.canvas.delete(pipe[name])
            self.pipes.remove(pipe)

        if not self.pipes or float(self.pipes[-1]["x"]) < WIDTH - 245:
            self.spawn_pipe()

    def spawn_pipe(self) -> None:
        gap = {"Relaxed": 210, "Classic": 190, "Challenge": 170}[self.difficulty]
        gap_y = random.randint(150, GROUND_Y - 150)
        x = WIDTH

        top = self.canvas.create_rectangle(x, 0, x + 70, gap_y - gap // 2,
                                           fill="#55ad46", outline="#36772b", width=3)
        bottom = self.canvas.create_rectangle(x, gap_y + gap // 2, x + 70, GROUND_Y,
                                              fill="#55ad46", outline="#36772b", width=3)
        top_lip = self.canvas.create_rectangle(x - 8, gap_y - gap // 2 - 22,
                                               x + 78, gap_y - gap // 2,
                                               fill="#67c44f", outline="#36772b", width=3)
        bottom_lip = self.canvas.create_rectangle(x - 8, gap_y + gap // 2,
                                                  x + 78, gap_y + gap // 2 + 22,
                                                  fill="#67c44f", outline="#36772b", width=3)
        self.pipes.append({"top": top, "bottom": bottom, "top_lip": top_lip,
                           "bottom_lip": bottom_lip, "x": float(x), "scored": False,
                           "gap_y": gap_y})

    def update_bird(self, dt: float) -> None:
        gravity = {"Relaxed": 820, "Classic": 900, "Challenge": 980}[self.difficulty]
        self.bird_velocity = min(self.bird_velocity + gravity * dt, 420)
        distance = self.bird_velocity * dt
        self.bird_y += distance
        for item in self.bird_group:
            self.canvas.move(item, 0, distance)

        target_tilt = max(-20, min(70, self.bird_velocity * 0.18))
        self.bird_tilt += (target_tilt - self.bird_tilt) * min(1.0, dt * 8)

        box = self.canvas.bbox(self.bird)
        if box and (box[3] >= GROUND_Y or box[1] <= 0 or self.hit_pipe()):
            self.end_game()

    def end_game(self) -> None:
        if self.game_over:
            return
        self.game_over = True
        self.running = False
        self.best_score = max(self.best_score, self.score)
        self.save()

        panel = self.canvas.create_rectangle(92, 210, 388, 410,
                                             fill="#fff8dc", outline="#c69c55", width=4)
        title = self.canvas.create_text(WIDTH // 2, 250, text="FLIGHT COMPLETE",
                                        fill="#315866", font=("Arial", 26, "bold"))
        score = self.canvas.create_text(WIDTH // 2, 310, text=f"Score  {self.score}",
                                        fill="#c84b31", font=("Arial", 22, "bold"))
        best = self.canvas.create_text(WIDTH // 2, 345, text=f"Best  {self.best_score}",
                                       fill="#6f7d82", font=("Arial", 15, "bold"))
        hint = self.canvas.create_text(WIDTH // 2, 382,
                                       text="Click or press R to fly again",
                                       fill="#315866", font=("Arial", 12, "bold"))
        self.game_over_items = [panel, title, score, best, hint]

    def loop(self) -> None:
        if getattr(self, "closed", False):
            return
        now = time.perf_counter()
        dt = min(now - self.last_time, 0.035)
        self.last_time = now

        self.move_parallax(dt)
        self.move_ground(dt)
        self.update_particles(dt)

        if self.running and not self.paused:
            self.update_bird(dt)
            self.update_pipes(dt)

        self.root.after(16, self.loop)


def run_game(root=None, on_exit=None) -> None:
    owns_window = root is None
    if root is None:
        root = tk.Tk()
    SkyHopper(root, on_exit=on_exit)
    if owns_window:
        root.mainloop()
