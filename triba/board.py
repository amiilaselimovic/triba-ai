"""Tabla za igru Triba: tačke, izbačene tačke, trouglovi i provjera poteza."""

from triba.geometry import collinear, segments_touch, lattice_points
 
 
class Board:
    def __init__(self, rows, cols, removed=None):
        """Nova, prazna tabla sa rows x cols tačaka.
        removed: tačke izbačene iz igre (posebna ploča). Ne mogu biti vrh trougla, ali stranica trougla smije preći preko njih.
        """
        self.rows = rows
        self.cols = cols
        # set(...) pravi kopiju, da izmjena table ne promijeni skup koji je poslan izvana
        self.removed = set(removed) if removed else set()
        self.triangles = []  # odigrani trouglovi, redom kako su odigrani (trojke tačaka)
        self.segments = []   # sve stranice svih trouglova, kao parovi tačaka (p, q)
        self.dead = set()    # "mrtve" tačke: leže na nekoj stranici i ne mogu se više koristiti
 
    def in_board(self, p):
        """True ako je tačka p unutar table."""
        return 0 <= p[0] < self.rows and 0 <= p[1] < self.cols
 
    def is_free(self, p):
        """True ako tačka p smije biti vrh novog trougla:
        na tabli je, nije izbačena i ne leži ni na jednoj stranici."""
        return self.in_board(p) and p not in self.removed and p not in self.dead
 
    def free_points(self):
        """Lista svih slobodnih tačaka, red po red."""
        return [(r, c) for r in range(self.rows) for c in range(self.cols)
                if self.is_free((r, c))]
 
    def check_move(self, a, b, c):
        """Provjerava da li je trougao (a, b, c) dozvoljen potez.
 
        Vraća (True, "") ako jeste, ili (False, razlog) ako nije.
        Razlog prikazuje aplikacija kad čovjek klikne nedozvoljen potez.
        """
        # 1. Tri različite tačke
        if a == b or b == c or a == c:
            return False, "tacke moraju biti razlicite"
        # 2. Svaki vrh mora biti slobodan
        for p in (a, b, c):
            if not self.in_board(p):
                return False, f"tacka {p} je van table"
            if p in self.removed:
                return False, f"tacka {p} je izbacena"
            if p in self.dead:
                # pokriva pravila "zajednički vrh" i "vrh na stranici postojećeg trougla"
                return False, f"tacka {p} je vec iskoristena"
        # 3. Tri tačke ne smiju ležati na istoj pravoj
        if collinear(a, b, c):
            return False, "tacke leze na istoj pravoj"
        # 4. Nijedna nova stranica ne smije imati zajedničku tačku
        #    ni sa jednom postojećom stranicom (sječenje ili dodir).
        #    Trougao unutar drugog trougla prolazi ovu provjeru, jer se ne dodiruju.
        for s1, s2 in ((a, b), (b, c), (c, a)):
            for t1, t2 in self.segments:
                if segments_touch(s1, s2, t1, t2):
                    return False, "trougao dodiruje ili sijece postojeci trougao"
        return True, ""
 
    def is_legal(self, a, b, c):
        """Kraći oblik od check_move kad nam razlog ne treba."""
        return self.check_move(a, b, c)[0]
 
    def play(self, a, b, c):
        """Odigra trougao (a, b, c). Baca ValueError ako potez nije dozvoljen."""
        ok, reason = self.check_move(a, b, c)
        if not ok:
            raise ValueError(f"Nedozvoljen potez {a}, {b}, {c}: {reason}")
        self.triangles.append((a, b, c))
        for s1, s2 in ((a, b), (b, c), (c, a)):
            self.segments.append((s1, s2))
            # sve tačke mreže na stranici (i vrhovi) postaju mrtve
            for p in lattice_points(s1, s2):
                if self.in_board(p):
                    self.dead.add(p)
 
    def side_ok(self, p, q):
        """True ako duž PQ ne dodiruje nijednu postojeću stranicu."""
        for t1, t2 in self.segments:
            if segments_touch(p, q, t1, t2):
                return False
        return True
 
    def legal_moves(self, limit=None):
        """Lista svih dozvoljenih poteza.
 
        Ako je zadan limit i poteza ima više od limit, vraća None (prestaje rano).
        Ubrzanje: svaki PAR slobodnih tačaka provjerimo samo jednom (ok[i][j]),
        umjesto da istu duž provjeravamo u svakom trouglu u kojem se javlja.
        """
        free = self.free_points()
        n = len(free)
        # ok[i][j] je True ako duž od free[i] do free[j] ne dodiruje nijednu stranicu
        ok = [[False] * n for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                ok[i][j] = ok[j][i] = self.side_ok(free[i], free[j])
        moves = []
        # i < j < k: svaka trojka se gleda tačno jednom
        for i in range(n):
            for j in range(i + 1, n):
                if not ok[i][j]:
                    continue  # duž ij je blokirana, nijedan trougao s njom ne valja
                for k in range(j + 1, n):
                    # trougao valja ako su sve tri stranice slobodne i tačke nisu na pravoj
                    if ok[i][k] and ok[j][k] and not collinear(free[i], free[j], free[k]):
                        moves.append((free[i], free[j], free[k]))
                        if limit is not None and len(moves) > limit:
                            return None  # previše poteza, ne nabrajamo dalje
        return moves
 
    def has_move(self):
        """True ako postoji bar jedan dozvoljen potez.
 
        legal_moves(limit=0) prestaje čim nađe prvi potez (vraća None),
        a vraća [] ako poteza nema.
        """
        return self.legal_moves(limit=0) != []
 
    def copy(self):
        """Nezavisna kopija table: AI na njoj isprobava poteze bez mijenjanja prave table."""
        new = Board(self.rows, self.cols, self.removed)
        new.triangles = list(self.triangles)  # list(...) i set(...) prave nove kopije
        new.segments = list(self.segments)
        new.dead = set(self.dead)
        return new
 
    def __str__(self):
        """Tekstualni prikaz za print(board): . slobodna, x mrtva, razmak izbačena."""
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
 