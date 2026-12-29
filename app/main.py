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

# ---------- Izgled ----------
BG = "#eef1f6"            # pozadina prozora
PANEL = "#1e293b"         # bocni panel
PANEL_TEXT = "#e2e8f0"
PANEL_MUTED = "#94a3b8"
CARD = "#ffffff"          # pozadina table
ACCENT = "#6366f1"        # boja dugmadi
FONT = "Segoe UI"
MARGIN = 36               # prazan prostor oko tacaka unutar table
BAR = 10                  # sirina traka koje pokazuju ko je na potezu
COLORS = [                # (linija, popuna) za igraca 1 i igraca 2
    ("#2563eb", "#dbeafe"),
    ("#ea580c", "#ffedd5"),
]
NAMES = ["plavi", "narandžasti"]
PLAYER_TYPES = ["Čovjek", "AI", "Slučajni"]


def setup_style(root):
    """Moderan, ravan izgled ttk elemenata."""
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", font=(FONT, 10), background=PANEL, foreground=PANEL_TEXT)
    style.configure("Panel.TFrame", background=PANEL)
    style.configure("Panel.TLabel", background=PANEL, foreground=PANEL_MUTED, font=(FONT, 9))
    style.configure("Title.TLabel", background=PANEL, foreground="white", font=(FONT, 20, "bold"))
    style.configure("Section.TLabel", background=PANEL, foreground="white", font=(FONT, 11, "bold"))
    style.configure("Panel.TCheckbutton", background=PANEL, foreground=PANEL_TEXT,
                    indicatorbackground="#334155", indicatorforeground="white")
    style.map("Panel.TCheckbutton", background=[("active", PANEL)],
              indicatorbackground=[("selected", ACCENT)])
    style.configure("Accent.TButton", background=ACCENT, foreground="white", borderwidth=0,
                    focusthickness=0, padding=(10, 8), font=(FONT, 10, "bold"))
    style.map("Accent.TButton", background=[("active", "#4f46e5"), ("pressed", "#4338ca")])
    style.configure("Flat.TButton", background="#334155", foreground="white", borderwidth=0,
                    focusthickness=0, padding=(10, 7))
    style.map("Flat.TButton", background=[("active", "#475569")])
    style.configure("Nav.TButton", background=CARD, foreground="#1e293b", borderwidth=0,
                    focusthickness=0, padding=(12, 6), font=(FONT, 11))
    style.map("Nav.TButton", background=[("active", "#e2e8f0")])
    for widget in ("TCombobox", "TSpinbox"):
        style.configure(widget, fieldbackground="#334155", background="#475569",
                        foreground="white", arrowcolor="white", bordercolor="#334155",
                        lightcolor="#334155", darkcolor="#334155", borderwidth=1, padding=4)
        style.map(widget, fieldbackground=[("readonly", "#334155")],
                  foreground=[("readonly", "white")])
    root.option_add("*TCombobox*Listbox.background", "#334155")
    root.option_add("*TCombobox*Listbox.foreground", "white")
    root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)


class TribaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Triba")
        self.configure(bg=BG)
        self.geometry("1100x760")
        self.minsize(820, 560)
        setup_style(self)

        self.rows_var = tk.IntVar(value=8)
        self.cols_var = tk.IntVar(value=10)
        self.type_vars = [tk.StringVar(value="Čovjek"), tk.StringVar(value="AI")]
        self.time_var = tk.DoubleVar(value=0.5)
        self.edit_var = tk.BooleanVar(value=False)

        self.removed = set()     # izbacene tacke posebne ploce
        self.moves = []          # svi odigrani potezi (trouglovi), redom
        self.view = 0            # koliko poteza se prikazuje (za pregled partije)
        self.selected = []       # tacke koje je covjek kliknuo u ovom potezu
        self.game_over = False
        self.message = ""        # poruka ispod table (npr. zasto je potez odbijen)
        self.ai_queue = queue.Queue()
        self.ai_running = False
        self.generation = 0      # povecava se pri novoj partiji, da stari AI rezultat ne stigne

        # raspored: bocni panel lijevo (fiksna sirina), tabla desno (siri se s prozorom)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self.build_panel()
        self.build_main()

        self.new_game()
        self.after(50, self.poll_ai)

    # ---------- Kontrole ----------

    def build_panel(self):
        panel = ttk.Frame(self, style="Panel.TFrame", padding=(20, 20))
        panel.grid(row=0, column=0, sticky="ns")

        ttk.Label(panel, text="Triba", style="Title.TLabel").pack(anchor="w")

        ttk.Label(panel, text="Tabla", style="Section.TLabel").pack(anchor="w", pady=(0, 6))
        size = ttk.Frame(panel, style="Panel.TFrame")
        size.pack(fill="x")
        for i, (label, var) in enumerate((("Redovi", self.rows_var), ("Kolone", self.cols_var))):
            ttk.Label(size, text=label, style="Panel.TLabel").grid(row=0, column=i, sticky="w")
            ttk.Spinbox(size, from_=2, to=20, width=6, textvariable=var).grid(
                row=1, column=i, sticky="w", padx=(0, 10))
        ttk.Checkbutton(panel, text="Izbacivanje tačaka", variable=self.edit_var,
                        style="Panel.TCheckbutton", command=self.on_edit_toggle).pack(anchor="w", pady=(10, 0))

        ttk.Label(panel, text="Igrači", style="Section.TLabel").pack(anchor="w", pady=(20, 6))
        for i in range(2):
            row = ttk.Frame(panel, style="Panel.TFrame")
            row.pack(fill="x", pady=3)
            dot = tk.Canvas(row, width=14, height=14, bg=PANEL, highlightthickness=0)
            dot.create_oval(2, 2, 12, 12, fill=COLORS[i][0], outline="")
            dot.pack(side="left")
            ttk.Label(row, text=f"Igrač {i + 1}", style="Panel.TLabel").pack(side="left", padx=(6, 0))
            box = ttk.Combobox(row, values=PLAYER_TYPES, width=10, state="readonly",
                               textvariable=self.type_vars[i])
            box.pack(side="right")
            box.bind("<<ComboboxSelected>>", lambda e: self.next_turn())
        row = ttk.Frame(panel, style="Panel.TFrame")
        row.pack(fill="x", pady=3)
        ttk.Label(row, text="AI sekundi po potezu", style="Panel.TLabel").pack(side="left")
        ttk.Spinbox(row, from_=0.1, to=10, increment=0.1, width=6,
                    textvariable=self.time_var).pack(side="right")

        ttk.Button(panel, text="Nova partija", style="Accent.TButton",
                   command=self.new_game).pack(fill="x", pady=(24, 8))
        ttk.Button(panel, text="Snimi partiju", style="Flat.TButton",
                   command=self.save_game).pack(fill="x", pady=4)
        ttk.Button(panel, text="Učitaj partiju", style="Flat.TButton",
                   command=self.load_game).pack(fill="x", pady=4)

        legend = tk.Canvas(panel, width=220, height=80, bg=PANEL, highlightthickness=0)
        legend.pack(side="bottom", anchor="w")
        items = [("#cbd5e1", "slobodna tačka"), ("#0f172a", "iskorištena tačka"), (None, "izbačena tačka")]
        for k, (color, text) in enumerate(items):
            y = 12 + 24 * k
            if color:
                legend.create_oval(4, y - 6, 16, y + 6, fill=color, outline="#64748b")
            else:
                legend.create_line(4, y - 6, 16, y + 6, fill="#f87171", width=2)
                legend.create_line(4, y + 6, 16, y - 6, fill="#f87171", width=2)
            legend.create_text(26, y, text=text, anchor="w", fill=PANEL_MUTED, font=(FONT, 9))

    def build_main(self):
        main = tk.Frame(self, bg=BG)
        main.grid(row=0, column=1, sticky="nsew", padx=20, pady=16)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(1, weight=1)

        self.status = tk.Label(main, bg=BG, font=(FONT, 15, "bold"), anchor="w", justify="left")
        self.status.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self.canvas = tk.Canvas(main, bg=BG, highlightthickness=0)
        self.canvas.grid(row=1, column=0, sticky="nsew")
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Configure>", lambda e: self.redraw())

        nav = tk.Frame(main, bg=BG)
        nav.grid(row=2, column=0, pady=(10, 0))
        ttk.Button(nav, text="⏮", style="Nav.TButton", command=lambda: self.go_to(0)).pack(side="left", padx=2)
        ttk.Button(nav, text="◀", style="Nav.TButton", command=lambda: self.go_to(self.view - 1)).pack(side="left", padx=2)
        self.move_label = tk.Label(nav, bg=BG, fg="#334155", font=(FONT, 11), width=14)
        self.move_label.pack(side="left", padx=8)
        ttk.Button(nav, text="▶", style="Nav.TButton", command=lambda: self.go_to(self.view + 1)).pack(side="left", padx=2)
        ttk.Button(nav, text="⏭", style="Nav.TButton", command=lambda: self.go_to(len(self.moves))).pack(side="left", padx=2)

    # ---------- Stanje partije ----------

    def new_game(self):
        rows = max(2, min(20, self.rows_var.get()))
        cols = max(2, min(20, self.cols_var.get()))
        if (rows, cols) != getattr(self, "size", None):
            self.removed = set()  # nova velicina: izbacene tacke ne vaze vise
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
        return self.view % 2  # 0 = igrac 1, 1 = igrac 2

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
                    continue  # rezultat stare partije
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
        s, ox, oy = self.layout()
        c = round((x - ox) / s)
        r = round((y - oy) / s)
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
            self.selected.remove(p)  # drugi klik na istu tacku ponistava izbor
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
            self.next_turn()  # izbacivanje gotovo: ako je racunar na potezu, neka igra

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
            self.type_vars[i].set("Čovjek")  # ucitana partija se ne nastavlja sama
        self.redraw()

    # ---------- Crtanje ----------

    def layout(self):
        """Razmak izmedju tacaka i polozaj tacke (0, 0), prema trenutnoj velicini platna.

        Tabla se uvecava s prozorom i uvijek stoji na sredini platna.
        """
        rows, cols = self.size
        w = max(self.canvas.winfo_width(), 100)
        h = max(self.canvas.winfo_height(), 100)
        s = min((w - 2 * MARGIN - 2 * BAR) / max(cols - 1, 1),
                (h - 2 * MARGIN) / max(rows - 1, 1))
        ox = (w - (cols - 1) * s) / 2
        oy = (h - (rows - 1) * s) / 2
        return s, ox, oy

    def xy(self, p):
        s, ox, oy = self.layout()
        return ox + p[1] * s, oy + p[0] * s

    def redraw(self):
        cv = self.canvas
        cv.delete("all")
        board = self.board_at(self.view)
        player = self.current_player()
        line, fill = COLORS[player]
        rows, cols = self.size
        s, ox, oy = self.layout()

        # bijela "kartica" table i trake u boji igraca koji je na potezu
        x0, y0 = ox - MARGIN, oy - MARGIN
        x1, y1 = ox + (cols - 1) * s + MARGIN, oy + (rows - 1) * s + MARGIN
        if not self.game_over and self.is_live():
            cv.create_rectangle(x0 - BAR, y0, x0, y1, fill=line, width=0)
            cv.create_rectangle(x1, y0, x1 + BAR, y1, fill=line, width=0)
        cv.create_rectangle(x0, y0, x1, y1, fill=CARD, outline="#dbe1ea")

        # trouglovi: veci se crtaju prvi, da trougao unutar drugog ostane vidljiv
        shown = list(enumerate(self.moves[:self.view]))
        shown.sort(key=lambda item: -abs(cross(*item[1])))
        for i, t in shown:
            ln, fl = COLORS[i % 2]
            coords = [v for p in t for v in self.xy(p)]
            line_width = 3 if i == self.view - 1 else 2  # posljednji potez deblje
            cv.create_polygon(coords, fill=fl, outline=ln, width=line_width, joinstyle="round")

        # tacke
        rad = max(2.5, min(7, s / 6))
        for r in range(rows):
            for c in range(cols):
                p = (r, c)
                x, y = self.xy(p)
                if p in self.removed:
                    cv.create_line(x - rad, y - rad, x + rad, y + rad, fill="#ef4444", width=2)
                    cv.create_line(x - rad, y + rad, x + rad, y - rad, fill="#ef4444", width=2)
                elif p in board.dead:
                    cv.create_oval(x - rad, y - rad, x + rad, y + rad, fill="#0f172a", outline="")
                else:
                    cv.create_oval(x - rad, y - rad, x + rad, y + rad, fill="#cbd5e1", outline="#94a3b8")
        for p in self.selected:
            x, y = self.xy(p)
            cv.create_oval(x - rad - 4, y - rad - 4, x + rad + 4, y + rad + 4, outline=line, width=3)

        # tekst iznad table
        if not self.is_live():
            text, color = f"Pregled partije: stanje nakon poteza {self.view}", "#475569"
        elif self.game_over:
            text, color = self.message, "#15803d"
        elif self.edit_var.get():
            text, color = "Klikni tačke koje želiš izbaciti, pa isključi izbacivanje.", "#dc2626"
        else:
            kind = self.type_vars[player].get()
            text = f"Na potezu: Igrač {player + 1} ({NAMES[player]}, {kind})"
            if self.ai_running:
                text += " · razmišlja..."
            color = line
        if self.message and not self.game_over:
            text += f"\n{self.message}"
        self.status.config(text=text, fg=color)
        self.move_label.config(text=f"Potez {self.view} / {len(self.moves)}")


def main():
    try:
        import ctypes
        # Windows sa skaliranjem ekrana (125 %, 150 %) inace razvuce prozor kao sliku,
        # pa tacke izgledaju mutno i razvuceno. Ovim Windows crta prozor u punoj rezoluciji.
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass  # nije Windows
    TribaApp().mainloop()


if __name__ == "__main__":
    main()
