import tkinter as tk

from sky_hopper import run_game as run_sky_hopper
from snake_game import run_game as run_snake
from pong_game import run_game as run_pong
from memory_match import run_game as run_memory


class ArcadeMenu:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Arcade Hub")
        self.root.geometry("900x650")
        self.root.resizable(False, False)
        self.root.configure(bg="#101827")
        self.game_window = None

        title = tk.Label(root, text="ARCADE HUB", bg="#101827", fg="#f5d76e",
                         font=("Arial", 34, "bold"))
        title.pack(pady=(28, 4))

        subtitle = tk.Label(root, text="Choose your game",
                            bg="#101827", fg="#aebbd0", font=("Arial", 15))
        subtitle.pack(pady=(0, 24))

        cards = tk.Frame(root, bg="#101827")
        cards.pack(pady=10)

        games = [
            ("SKY HOPPER", "Relaxed flight • Pipes • Best score", "#70c5ce", run_sky_hopper),
            ("SNAKE", "Grid action • Food • Growing tail", "#55b96a", run_snake),
            ("NEON PONG", "Fast paddle play • Computer rival", "#63d6b2", run_pong),
            ("MEMORY MATCH", "Pairs • Moves • Time challenge", "#b69ad6", run_memory),
        ]

        for index, (name, description, color, launcher) in enumerate(games):
            row = index // 2
            col = index % 2
            card = tk.Frame(cards, width=380, height=190, bg="#1a2638",
                            highlightbackground=color, highlightthickness=3)
            card.grid(row=row, column=col, padx=18, pady=14)
            card.grid_propagate(False)

            name_label = tk.Label(card, text=name, bg="#1a2638", fg=color,
                                  font=("Arial", 21, "bold"))
            name_label.pack(pady=(24, 8))

            description_label = tk.Label(card, text=description, bg="#1a2638",
                                         fg="#d8dfeb", font=("Arial", 12))
            description_label.pack(pady=(0, 20))

            button = tk.Button(card, text="PLAY", command=lambda fn=launcher: self.open_game(fn),
                               bg=color, fg="#102038", activebackground="#f5d76e",
                               font=("Arial", 13, "bold"), width=16, height=2,
                               relief="flat", cursor="hand2")
            button.pack()

            for widget in (card, name_label, description_label):
                widget.bind("<Button-1>", lambda event, fn=launcher: self.open_game(fn))

        footer = tk.Label(root, text="Choose a game • Press Escape in any game to return",
                          bg="#101827", fg="#7f8da3", font=("Arial", 11))
        footer.pack(pady=12)

        self.root.protocol("WM_DELETE_WINDOW", self.close_arcade)

    def open_game(self, game_launcher):
        self.root.withdraw()
        self.game_window = tk.Toplevel(self.root)
        self.game_window.focus_force()

        def return_to_menu():
            self.game_window = None
            if self.root.winfo_exists():
                self.root.deiconify()
                self.root.lift()
                self.root.focus_force()

        game_launcher(self.game_window, on_exit=return_to_menu)

    def close_arcade(self):
        if self.game_window is not None:
            try:
                self.game_window.destroy()
            except tk.TclError:
                pass
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    ArcadeMenu(root)
    root.mainloop()
