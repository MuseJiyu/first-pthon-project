import random
import time
import tkinter as tk


class MemoryMatch:
    def __init__(self, window: tk.Misc, on_exit=None):
        self.window = window
        self.on_exit = on_exit
        self.window.title("Memory Match")
        self.window.resizable(False, False)
        self.cols = 4
        self.rows = 4
        self.card_w = 120
        self.card_h = 110
        self.margin_x = 100
        self.margin_y = 70
        self.width = 700
        self.height = 580
        self.canvas = tk.Canvas(window, width=self.width, height=self.height,
                                bg="#2d2440", highlightthickness=0)
        self.canvas.pack()
        self.started = False
        self.closed = False
        self.first_card = None
        self.locked = False
        self.moves = 0
        self.matches = 0
        self.start_time = 0.0
        self.elapsed = 0.0
        self.cards = []
        self.card_items = {}
        self.reset_deck()
        self.draw_board()

        window.bind("<Escape>", lambda e: self.exit_game())
        window.bind("<r>", lambda e: self.restart())
        window.protocol("WM_DELETE_WINDOW", self.exit_game)
        self.canvas.bind("<Button-1>", self.click_card)
        self.clock_loop()

    def reset_deck(self):
        symbols = list("AABBCCDDEEFFGGHH")
        random.shuffle(symbols)
        self.cards = symbols

    def draw_board(self):
        self.canvas.delete("all")
        self.canvas.create_rectangle(0, 0, self.width, self.height,
                                     fill="#2d2440", outline="")
        self.card_items = {}
        for index, symbol in enumerate(self.cards):
            row = index // self.cols
            col = index % self.cols
            x1 = self.margin_x + col * (self.card_w + 20)
            y1 = self.margin_y + row * (self.card_h + 20)
            x2 = x1 + self.card_w
            y2 = y1 + self.card_h
            back = self.canvas.create_rectangle(x1, y1, x2, y2,
                                                fill="#6f5a91", outline="#b9a1d8", width=3)
            glow = self.canvas.create_text((x1 + x2) // 2, (y1 + y2) // 2,
                                           text="?", fill="#efe8ff",
                                           font=("Arial", 30, "bold"))
            self.card_items[index] = {"back": back, "face": glow,
                                      "symbol": symbol, "matched": False,
                                      "revealed": False}

        self.status_item = self.canvas.create_text(
            350, 28, text=f"Moves {self.moves}   •   Time {int(self.elapsed)}s",
            fill="#efe8ff", font=("Arial", 16, "bold"))
        self.canvas.create_text(350, 552, text="R — restart   •   Escape — arcade menu",
                                fill="#b9a1d8", font=("Arial", 12, "bold"))

    def click_card(self, event):
        if self.locked:
            return
        if not self.started:
            self.started = True
            self.start_time = time.perf_counter()

        index = self.card_at(event.x, event.y)
        if index is None:
            return
        card = self.card_items[index]
        if card["matched"] or card["revealed"]:
            return

        card["revealed"] = True
        self.canvas.itemconfigure(card["back"], fill="#f5efff", outline="#ffffff")
        self.canvas.itemconfigure(card["face"], text=card["symbol"], fill="#4a385e")

        if self.first_card is None:
            self.first_card = index
            return

        self.moves += 1
        self.first_card_data = self.card_items[self.first_card]
        second = card
        if self.first_card_data["symbol"] == second["symbol"]:
            self.first_card_data["matched"] = True
            second["matched"] = True
            self.canvas.itemconfigure(self.first_card_data["back"], fill="#86d39a")
            self.canvas.itemconfigure(second["back"], fill="#86d39a")
            self.first_card = None
            self.matches += 1
            if self.matches == 8:
                self.win_game()
        else:
            first_index = self.first_card
            self.locked = True
            self.first_card = None
            self.window.after(700, lambda: self.hide_cards(first_index, index))
        self.draw_status()

    def hide_cards(self, first_index, second_index):
        if self.closed:
            return
        for index in (first_index, second_index):
            card = self.card_items[index]
            card["revealed"] = False
            self.canvas.itemconfigure(card["back"], fill="#6f5a91", outline="#b9a1d8")
            self.canvas.itemconfigure(card["face"], text="?", fill="#efe8ff")
        self.locked = False

    def card_at(self, x, y):
        for index, card in self.card_items.items():
            box = self.canvas.bbox(card["back"])
            if box and box[0] <= x <= box[2] and box[1] <= y <= box[3]:
                return index
        return None

    def draw_status(self):
        if hasattr(self, "status_item"):
            self.canvas.itemconfigure(
                self.status_item,
                text=f"Moves {self.moves}   •   Time {int(self.elapsed)}s")

    def clock_loop(self):
        if self.closed:
            return
        if self.started:
            self.elapsed = time.perf_counter() - self.start_time
        self.draw_status()
        self.canvas.after(250, self.clock_loop)

    def win_game(self):
        self.started = False
        self.canvas.create_rectangle(150, 190, 550, 390,
                                     fill="#403258", outline="#d9c8ef", width=3)
        self.canvas.create_text(350, 240, text="ALL MATCHED!", fill="#ffd166",
                                font=("Arial", 28, "bold"))
        self.canvas.create_text(350, 300,
                                text=f"Moves {self.moves}   •   Time {int(self.elapsed)}s",
                                fill="white", font=("Arial", 16, "bold"))
        self.canvas.create_text(350, 350, text="Press R to play again",
                                fill="#b9a1d8", font=("Arial", 13, "bold"))

    def restart(self):
        self.started = False
        self.first_card = None
        self.locked = False
        self.moves = 0
        self.matches = 0
        self.elapsed = 0.0
        self.reset_deck()
        self.draw_board()

    def exit_game(self):
        self.closed = True
        self.window.destroy()
        if self.on_exit:
            self.on_exit()


def run_game(window, on_exit=None):
    return MemoryMatch(window, on_exit)
