from triba.geometry import collinear, segments_touch, lattice_points


class Board:
    def __init__(self, rows, cols, removed=None):
     
        self.rows = rows
        self.cols = cols
        self.removed = set(removed) if removed else set()
        self.triangles = []  
        self.segments = []  
        self.dead = set()    

    def in_board(self, p):

        return 0 <= p[0] < self.rows and 0 <= p[1] < self.cols

    def is_free(self, p):

        return self.in_board(p) and p not in self.removed and p not in self.dead

    def free_points(self):
       
        return [(r, c) for r in range(self.rows) for c in range(self.cols)
                if self.is_free((r, c))]

    def check_move(self, a, b, c):

        if a == b or b == c or a == c:
            return False, "tacke moraju biti razlicite"
        for p in (a, b, c):
            if not self.in_board(p):
                return False, f"tacka {p} je van table"
            if p in self.removed:
                return False, f"tacka {p} je izbacena"
            if p in self.dead:
                return False, f"tacka {p} je vec iskoristena"
        if collinear(a, b, c):
            return False, "tacke leze na istoj pravoj"
        for s1, s2 in ((a, b), (b, c), (c, a)):
            for t1, t2 in self.segments:
                if segments_touch(s1, s2, t1, t2):
                    return False, "trougao dodiruje ili sijece postojeci trougao"
        return True, ""

    def is_legal(self, a, b, c):
        return self.check_move(a, b, c)[0]

    def play(self, a, b, c):
        
        ok, reason = self.check_move(a, b, c)
        if not ok:
            raise ValueError(f"Nedozvoljen potez {a}, {b}, {c}: {reason}")
        self.triangles.append((a, b, c))
        for s1, s2 in ((a, b), (b, c), (c, a)):
            self.segments.append((s1, s2))
            for p in lattice_points(s1, s2):
                if self.in_board(p):
                    self.dead.add(p)

    def side_ok(self, p, q):
        
        for t1, t2 in self.segments:
            if segments_touch(p, q, t1, t2):
                return False
        return True
    
    def legal_moves(self, limit=None):
        
        free = self.free_points()
        n = len(free)
        ok = [[False] * n for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                ok[i][j] = ok[j][i] = self.side_ok(free[i], free[j])
        moves = []
        for i in range(n):
            for j in range(i + 1, n):
                if not ok[i][j]:
                    continue
                for k in range(j + 1, n):
                    if ok[i][k] and ok[j][k] and not collinear(free[i], free[j], free[k]):
                        moves.append((free[i], free[j], free[k]))
                        if limit is not None and len(moves) > limit:
                            return None
        return moves 

    def has_move(self):
        """True ako postoji bar jedan dozvoljen potez.

        legal_moves(limit=0) prestaje cim nadje prvi potez (vraca None),
        a vraca [] ako poteza nema.
        """
        return self.legal_moves(limit=0) != []    


    def copy(self):
        new = Board(self.rows, self.cols, self.removed)
        new.triangles = list(self.triangles)
        new.segments = list(self.segments)
        new.dead = set(self.dead)
        return new

    def __str__(self):
        """Tekstualni prikaz: . slobodna, x mrtva, (razmak) izbacena."""
        lines = []
        for r in range(self.rows):
            row = []
            for c in range(self.cols):
                p = (r, c)
                if p in self.removed:
                    row.append(" ")
                elif p in self.dead:
                    row.append("x")
                else:
                    row.append(".")
            lines.append(" ".join(row))
        return "\n".join(lines)