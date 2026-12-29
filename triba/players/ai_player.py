import random
import time

from triba.geometry import segments_touch
from triba.players.graph import build_graph, bits, GraphSolver, TimeUp


# ---------- 1. Simetrija ----------

def thin_triangle(board):
    """Tanki trougao preko srednje kolone ili srednjeg reda, ili None."""
    rows, cols = board.rows, board.cols
    if rows < 2 or cols < 2:
        return None
    if cols % 2 == 1 and cols >= 3:
        m = cols // 2
        return ((0, m), (rows - 1, m - 1), (rows - 1, m + 1))
    if rows % 2 == 1 and rows >= 3:
        m = rows // 2
        return ((m, 0), (m - 1, cols - 1), (m + 1, cols - 1))
    return None


def mirror_point(board, p):
    if board.cols % 2 == 1:
        return (p[0], board.cols - 1 - p[1])
    return (board.rows - 1 - p[0], p[1])


def symmetry_move(board):
    """Potez po strategiji simetrije, ili None ako strategija ne vazi."""
    thin = thin_triangle(board)
    if thin is None:
        return None
    if any(mirror_point(board, p) not in board.removed for p in board.removed):
        return None  # izbacene tacke nisu simetricne
    if not board.triangles:
        return thin if board.is_legal(*thin) else None
    if board.triangles[0] != thin or len(board.triangles) % 2 == 1:
        return None  # nismo igrali tanki trougao kao prvi igrac
    last = board.triangles[-1]
    move = tuple(mirror_point(board, p) for p in last)
    return move if board.is_legal(*move) else None


# ---------- 2. i 3. Pretraga na grafu konflikata ----------

def small_triangles(board):
    """Svi dozvoljeni trouglovi unutar jednog kvadratica mreze (4 po kvadraticu)."""
    seg_boxes = [(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), a, b)
                 for a, b in board.segments]
    result = []
    for r in range(board.rows - 1):
        for c in range(board.cols - 1):
            A, B, C, D = (r, c), (r, c + 1), (r + 1, c), (r + 1, c + 1)
            for t in ((A, B, C), (A, B, D), (A, C, D), (B, C, D)):
                if not all(board.is_free(p) for p in t):
                    continue
                
                near = [s for s in seg_boxes
                        if s[0] <= r + 1 and s[1] >= r and s[2] <= c + 1 and s[3] >= c]
                if legal_near(t, near):
                    result.append(t)
    return result


def legal_near(t, near):
    """True ako nijedna stranica trougla t ne dodiruje nijednu stranicu iz liste near."""
    a, b, c = t
    for s1, s2 in ((a, b), (b, c), (c, a)):
        for s in near:
            if segments_touch(s1, s2, s[4], s[5]):
                return False
    return True


def greedy_count(kill, mask):
    """Procjena broja preostalih poteza: pohlepno biramo poteze dok ih ima."""
    count = 0
    while mask:
        i = (mask & -mask).bit_length() - 1
        mask &= ~kill[i]
        count += 1
    return count


class AIPlayer:
    def __init__(self, time_limit=0.2, seed=0, exact_free=200, exact_moves=500,
                 use_symmetry=True, node_limit=None):
        """time_limit: sekunde za tacnu pretragu i isto toliko za alfa-beta.
        node_limit: ako je zadan, umjesto vremena se ogranicava broj pozicija
        (isti rezultat na svakom racunaru, za ponovljive eksperimente)."""

        self.time_limit = time_limit
        self.rng = random.Random(seed)
        self.exact_free = exact_free
        self.exact_moves = exact_moves
        self.use_symmetry = use_symmetry
        self.node_limit = node_limit
        self.nodes = 0          
        self.last_mode = ""     

    def choose_move(self, board):
        # 1. Simetrija
        if self.use_symmetry:
            move = symmetry_move(board)
            if move is not None:
                self.last_mode = "simetrija"
                return move

        # 2. Tacna pretraga pred kraj
        free = board.free_points()
        if len(free) < 3:
            return None
        moves = None
        if len(free) <= self.exact_free:
            # None ako poteza ima vise od exact_moves (tada je tacna pretraga preskupa)
            moves = board.legal_moves(limit=self.exact_moves)
            if moves == []:
                return None
            if moves is not None:
                move = self.exact_move(moves)
                if move is not None:
                    self.last_mode = "tacno"
                    return move
        if moves is None:
            moves = small_triangles(board)
            if not moves: 
                moves = board.legal_moves()
                if not moves:
                    return None

        # 3. Alfa-beta s procjenom
        self.last_mode = "alfa-beta"
        return self.search_move(moves)

    def exact_move(self, moves):
        """Dobitni potez ako ga nadjemo na vrijeme; inace None."""
        kill = build_graph(moves)

        if self.node_limit is not None:
            solver = GraphSolver(kill, max_nodes=self.node_limit)
        else:
            solver = GraphSolver(kill, deadline=time.perf_counter() + self.time_limit)

        full = (1 << len(moves)) - 1
        order = list(range(len(moves)))
        self.rng.shuffle(order)
        try:
            for i in order:
                if solver.grundy(full & ~kill[i]) == 0: 
                    self.nodes = solver.nodes
                    return moves[i]
        except TimeUp:
            pass
        self.nodes = solver.nodes
        return None  

    def search_move(self, moves):
        kill = build_graph(moves)
        full = (1 << len(moves)) - 1
        order = list(range(len(moves)))
        self.rng.shuffle(order)
        deadline = time.perf_counter() + self.time_limit
        self.nodes = 0
        best = order[0]
        depth = 1
        while True:
            try:
                value, move = self.root(kill, full, order, depth, deadline)
            except TimeUp:
                break
            best = move
            order.remove(move)
            order.insert(0, move) 
            if abs(value) >= 1000 or depth >= len(moves):
                break  
            depth += 1
        return moves[best]

    def root(self, kill, full, order, depth, deadline):
        alpha, beta = -10000, 10000
        best_move = order[0]
        for i in order:
            value = -self.negamax(kill, full & ~kill[i], depth - 1, -beta, -alpha, deadline)
            if value > alpha:
                alpha, best_move = value, i
        return alpha, best_move

    def negamax(self, kill, mask, depth, alpha, beta, deadline):
        self.nodes += 1
        if self.node_limit is not None:
            if self.nodes > self.node_limit:
                raise TimeUp()
        elif self.nodes % 256 == 0 and time.perf_counter() > deadline:
            raise TimeUp()
        if mask == 0:
            return -1000  
        if depth == 0:
           
            return 1 if greedy_count(kill, mask) % 2 == 1 else -1
        for i in bits(mask):
            value = -self.negamax(kill, mask & ~kill[i], depth - 1, -beta, -alpha, deadline)
            if value > alpha:
                alpha = value
            if alpha >= beta:
                break  
        return alpha