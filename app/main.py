"""Graficka aplikacija za igru Triba (tkinter).

Pokretanje iz glavnog foldera projekta:
    python -m app.main
"""
import json
import queue
import threading
import tkinter as tk
from tkinter import filedialog, ttk

from triba.board import Board
from triba.geometry import cross
from triba.players.ai_player import AIPlayer, small_triangles
from triba.players.random_player import RandomPlayer

CANVAS = 640          
MARGIN = 30           
BAR = 14              
COLORS = [            
    ("#2b6cb0", "#bee3f8"),
    ("#dd6b20", "#feebc8"),
]
PLAYER_TYPES = ["Čovjek", "AI", "Slučajni"]


class TribaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Triba")
        self.resizable(False, False)

        self.rows_var = tk.IntVar(value=8)
        self.cols_var = tk.IntVar(value=10)
        self.type_vars = [tk.StringVar(value="Čovjek"), tk.StringVar(value="AI")]
        self.time_var = tk.DoubleVar(value=0.5)
        self.edit_var = tk.BooleanVar(value=False)

        self.removed = set()     
        self.moves = []          
        self.view = 0           
        self.selected = []      
        self.game_over = False
        self.message = ""       
        self.ai_queue = queue.Queue()
        self.ai_running = False
        self.generation = 0      

        self.build_controls()
        self.canvas = tk.Canvas(self, width=CANVAS + 2 * BAR, height=CANVAS, bg="white",
                                highlightthickness=0)
        self.canvas.grid(row=1, column=0, padx=8)
        self.canvas.bind("<Button-1>", self.on_click)
        self.status = tk.Label(self, font=("Segoe UI", 12, "bold"))
        self.status.grid(row=2, column=0, pady=4)
        self.build_replay_controls()

        self.new_game()
        self.after(50, self.poll_ai)

    # ---------- Kontrole ----------

    def build_controls(self):
        top = ttk.Frame(self, padding=6)
        top.grid(row=0, column=0, sticky="w")
        ttk.Label(top, text="Redovi").grid(row=0, column=0)
        ttk.Spinbox(top, from_=2, to=20, width=4, textvariable=self.rows_var).grid(row=0, column=1)
        ttk.Label(top, text="Kolone").grid(row=0, column=2, padx=(8, 0))
        ttk.Spinbox(top, from_=2, to=20, width=4, textvariable=self.cols_var).grid(row=0, column=3)
        for i in range(2):
            ttk.Label(top, text=f"Igrač {i + 1}").grid(row=0, column=4 + 2 * i, padx=(8, 0))
            box = ttk.Combobox(top, values=PLAYER_TYPES, width=9, state="readonly",
                               textvariable=self.type_vars[i])
            box.grid(row=0, column=5 + 2 * i)
            box.bind("<<ComboboxSelected>>", lambda e: self.next_turn())
        ttk.Label(top, text="AI s/potez").grid(row=0, column=8, padx=(8, 0))
        ttk.Spinbox(top, from_=0.1, to=10, increment=0.1, width=5,
                    textvariable=self.time_var).grid(row=0, column=9)

        ttk.Button(top, text="Nova partija", command=self.new_game).grid(row=1, column=0, columnspan=2, pady=4)
        ttk.Checkbutton(top, text="Izbacivanje tačaka", variable=self.edit_var,
                        command=self.on_edit_toggle).grid(row=1, column=2, columnspan=3)
        ttk.Button(top, text="Snimi partiju", command=self.save_game).grid(row=1, column=5, columnspan=2)
        ttk.Button(top, text="Učitaj partiju", command=self.load_game).grid(row=1, column=7, columnspan=2)

    def build_replay_controls(self):
        bottom = ttk.Frame(self, padding=4)
        bottom.grid(row=3, column=0)
        ttk.Button(bottom, text="⏮", width=4, command=lambda: self.go_to(0)).grid(row=0, column=0)
        ttk.Button(bottom, text="◀", width=4, command=lambda: self.go_to(self.view - 1)).grid(row=0, column=1)
        self.move_label = ttk.Label(bottom, width=16, anchor="center")
        self.move_label.grid(row=0, column=2)
        ttk.Button(bottom, text="▶", width=4, command=lambda: self.go_to(self.view + 1)).grid(row=0, column=3)
        ttk.Button(bottom, text="⏭", width=4, command=lambda: self.go_to(len(self.moves))).grid(row=0, column=4)

    # ---------- Stanje partije ----------

    def new_game(self):
        rows = max(2, min(20, self.rows_var.get()))
        cols = max(2, min(20, self.cols_var.get()))
        if (rows, cols) != getattr(self, "size", None):
            self.removed = set()  
        self.size = (rows, cols)
        self.moves = []
        self.view = 0
        self.selected = []
        self.game_over = False
        self.message = ""
        self.generation += 1
        self.ai_running = False
        self.redraw()
        self.next_turn()

    def board_at(self, k):
        """Tabla nakon prvih k poteza."""
        board = Board(self.size[0], self.size[1], self.removed)
        for move in self.moves[:k]:
            board.play(*move)
        return board

    def current_player(self):
        return self.view % 2  

    def is_live(self):
        """True ako gledamo posljednju poziciju (a ne pregled ranijeg poteza)."""
        return self.view == len(self.moves)

    def next_turn(self):
        """Provjeri kraj partije i, ako je na potezu racunar, pokreni ga."""
        if not self.is_live() or self.game_over or self.edit_var.get():
            return
        board = self.board_at(self.view)
        kind = self.type_vars[self.current_player()].get()
        if kind == "Čovjek":
            if not small_triangles(board) and not board.has_move():
                self.finish()
        else:
            self.start_computer(board, kind)
        self.redraw()

    def finish(self):
        self.game_over = True
        loser = self.current_player()
        self.message = f"Igrač {loser + 1} nema poteza. Pobjednik: Igrač {2 - loser}!"
        self.redraw()

    def play(self, move):
        self.moves.append(move)
        self.view = len(self.moves)
        self.selected = []
        self.message = ""
        self.redraw()
        self.next_turn()

    # ---------- Racunar (u posebnoj niti, da prozor ne zamrzne) ----------

    def start_computer(self, board, kind):
        if self.ai_running:
            return
        self.ai_running = True
        seed = len(self.moves)
        if kind == "AI":
            player = AIPlayer(time_limit=self.time_var.get(), seed=seed)
        else:
            player = RandomPlayer(seed=seed)
        generation = self.generation

        def work():
            move = player.choose_move(board)
            self.ai_queue.put((generation, move))

        threading.Thread(target=work, daemon=True).start()

    def poll_ai(self):
        try:
            while True:
                generation, move = self.ai_queue.get_nowait()
                if generation != self.generation:
                    continue 
                self.ai_running = False
                if move is None:
                    self.finish()
                else:
                    self.play(move)
        except queue.Empty:
            pass
        self.after(50, self.poll_ai)

    # ---------- Klik misem ----------

    def point_at(self, x, y):
        """Tacka mreze najbliza kliku, ili None ako je klik daleko od tacaka."""
        rows, cols = self.size
        s = self.spacing()
        c = round((x - BAR - MARGIN) / s)
        r = round((y - MARGIN) / s)
        if not (0 <= r < rows and 0 <= c < cols):
            return None
        px, py = self.xy((r, c))
        if (px - x) ** 2 + (py - y) ** 2 > (s / 2.5) ** 2:
            return None
        return (r, c)

    def on_click(self, event):
        p = self.point_at(event.x, event.y)
        if p is None:
            return
        if self.edit_var.get():
            self.toggle_removed(p)
            return
        if self.game_over or not self.is_live() or self.ai_running:
            return
        if self.type_vars[self.current_player()].get() != "Čovjek":
            return
        if p in self.selected:
            self.selected.remove(p)  
        else:
            self.selected.append(p)
        self.message = ""
        if len(self.selected) == 3:
            board = self.board_at(self.view)
            ok, reason = board.check_move(*self.selected)
            if ok:
                self.play(tuple(self.selected))
                return
            self.message = f"Nedozvoljen potez: {reason}"
            self.selected = []
        self.redraw()

    def on_edit_toggle(self):
        self.redraw()
        if not self.edit_var.get():
            self.next_turn()  

    def toggle_removed(self, p):
        if self.moves:
            self.message = "Tačke se mogu izbacivati samo prije prvog poteza."
        elif p in self.removed:
            self.removed.remove(p)
        else:
            self.removed.add(p)
        self.redraw()

    # ---------- Pregled partije ----------

    def go_to(self, k):
        k = max(0, min(len(self.moves), k))
        self.view = k
        self.selected = []
        self.redraw()
        if self.is_live():
            self.next_turn()

    # ---------- Snimanje i ucitavanje (JSON) ----------

    def save_game(self):
        path = filedialog.asksaveasfilename(defaultextension=".json",
                                            filetypes=[("Partija", "*.json")])
        if not path:
            return
        data = {
            "rows": self.size[0],
            "cols": self.size[1],
            "removed": sorted(self.removed),
            "moves": self.moves,
        }
        with open(path, "w") as f:
            json.dump(data, f)

    def load_game(self, path=None):
        path = path or filedialog.askopenfilename(filetypes=[("Partija", "*.json")])
        if not path:
            return
        with open(path) as f:
            data = json.load(f)
        self.generation += 1
        self.ai_running = False
        self.rows_var.set(data["rows"])
        self.cols_var.set(data["cols"])
        self.size = (data["rows"], data["cols"])
        self.removed = {tuple(p) for p in data["removed"]}
        self.moves = [tuple(tuple(p) for p in m) for m in data["moves"]]
        self.view = 0  # pregled krece od pocetka
        self.selected = []
        self.game_over = False
        self.message = "Učitana partija: koristi ▶ za pregled potez po potez."
        for i in range(2):
            self.type_vars[i].set("Čovjek")  
        self.redraw()

    # ---------- Crtanje ----------

    def spacing(self):
        rows, cols = self.size
        return min((CANVAS - 2 * MARGIN) / max(cols - 1, 1),
                   (CANVAS - 2 * MARGIN) / max(rows - 1, 1))

    def xy(self, p):
        s = self.spacing()
        return BAR + MARGIN + p[1] * s, MARGIN + p[0] * s

    def redraw(self):
        cv = self.canvas
        cv.delete("all")
        board = self.board_at(self.view)
        player = self.current_player()
        line, fill = COLORS[player]

        # velicina platna prema velicini table (da nema praznog prostora)
        s = self.spacing()
        rows, cols = self.size
        width = 2 * MARGIN + (cols - 1) * s
        height = 2 * MARGIN + (rows - 1) * s
        cv.config(width=width + 2 * BAR, height=height)

        # bocne trake u boji igraca koji je na potezu
        if not self.game_over:
            cv.create_rectangle(0, 0, BAR, height, fill=line, width=0)
            cv.create_rectangle(width + BAR, 0, width + 2 * BAR, height, fill=line, width=0)

        # trouglovi
        shown = list(enumerate(self.moves[:self.view]))
        shown.sort(key=lambda item: -abs(cross(*item[1])))
        for i, t in shown:
            ln, fl = COLORS[i % 2]
            coords = [v for p in t for v in self.xy(p)]
            line_width = 3 if i == self.view - 1 else 2  # posljednji potez deblje
            cv.create_polygon(coords, fill=fl, outline=ln, width=line_width)

        # tacke
        rad = max(2, min(6, s / 6))
        for r in range(rows):
            for c in range(cols):
                p = (r, c)
                x, y = self.xy(p)
                if p in self.removed:
                    cv.create_line(x - rad, y - rad, x + rad, y + rad, fill="#c53030", width=2)
                    cv.create_line(x - rad, y + rad, x + rad, y - rad, fill="#c53030", width=2)
                elif p in board.dead:
                    cv.create_oval(x - rad, y - rad, x + rad, y + rad, fill="#2d3748", outline="")
                else:
                    cv.create_oval(x - rad, y - rad, x + rad, y + rad, fill="#cbd5e0", outline="#718096")
        for p in self.selected:
            x, y = self.xy(p)
            cv.create_oval(x - rad - 3, y - rad - 3, x + rad + 3, y + rad + 3, outline=line, width=3)

        # tekst ispod table
        if not self.is_live():
            self.status.config(text=f"Pregled partije: stanje nakon poteza {self.view}"
                               + (f"\n{self.message}" if self.message else ""), fg="#4a5568")
        elif self.game_over:
            self.status.config(text=self.message, fg="#276749")
        elif self.edit_var.get():
            self.status.config(text="Klikni tačke koje želiš izbaciti, pa isključi izbacivanje.",
                               fg="#c53030")
        else:
            kind = self.type_vars[player].get()
            who = "plavi" if player == 0 else "narandžasti"
            text = f"Na potezu: Igrač {player + 1} ({who}, {kind})"
            if self.ai_running:
                text += ", razmišlja..."
            if self.message:
                text += f"\n{self.message}"
            self.status.config(text=text, fg=line)
        self.move_label.config(text=f"Potez {self.view} / {len(self.moves)}")

def main():
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass 
    TribaApp().mainloop()

if __name__ == "__main__":
    main()