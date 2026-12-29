"""Igra kao graf konflikata i tacno rjesavanje preko Grundy brojeva."""
import time

from triba.geometry import segments_touch


def sides(t):
    a, b, c = t
    return ((a, b), (b, c), (c, a))


def bbox(t):
    rs = [p[0] for p in t]
    cs = [p[1] for p in t]
    return min(rs), max(rs), min(cs), max(cs)


def conflict(t, u):
    """True ako trouglovi t i u ne mogu oba biti na tabli (stranice se dodiruju)."""
    for s1, s2 in sides(t):
        for q1, q2 in sides(u):
            if segments_touch(s1, s2, q1, q2):
                return True
    return False


def build_graph(moves):
    """Za svaki potez i vraca bitmasku poteza koje on unistava (ukljucujuci sebe)."""
    n = len(moves)
    boxes = [bbox(t) for t in moves]
    order = sorted(range(n), key=lambda i: boxes[i][0])
    kill = [1 << i for i in range(n)]
    for x in range(n):
        i = order[x]
        r0, r1, c0, c1 = boxes[i]
        for y in range(x + 1, n):
            j = order[y]
            s0, s1, d0, d1 = boxes[j]
            if s0 > r1:
                break 
            if d0 > c1 or d1 < c0:
                continue  
            if conflict(moves[i], moves[j]):
                kill[i] |= 1 << j
                kill[j] |= 1 << i
    return kill


def bits(mask):
    """Indeksi svih bitova koji su 1 u maski (redom, od najmanjeg)."""
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


class TimeUp(Exception):
    """Isteklo je vrijeme za pretragu."""


class GraphSolver:
    """Tacno rjesavanje igre na grafu konflikata (Grundy brojevi).

    Stanje igre je maska poteza koji su jos dozvoljeni. Potez i ostavlja
    masku mask & ~kill[i]. Igrac bez poteza (maska 0) gubi.
    """

    def __init__(self, kill, deadline=None, max_nodes=None):
        self.kill = kill
        self.memo = {}
        self.nodes = 0
        self.deadline = deadline  # time.perf_counter() vrijednost, ili None (bez limita)
        self.max_nodes = max_nodes  # najvise ovoliko pozicija, ili None (bez limita)

         
    def component(self, mask):
        """Komponenta povezanosti (u maski) koja sadrzi najmanji bit."""
        comp = frontier = mask & -mask
        while frontier:
            new = 0
            for i in bits(frontier):
                new |= self.kill[i]
            new &= mask & ~comp
            comp |= new
            frontier = new
        return comp

    def grundy(self, mask):
        if mask == 0:
            return 0
        if mask in self.memo:
            return self.memo[mask]
        self.nodes += 1
        if self.max_nodes is not None and self.nodes > self.max_nodes:
            raise TimeUp()
        
        if self.deadline is not None and self.nodes % 256 == 0 \
                and time.perf_counter() > self.deadline:
            raise TimeUp()
        comp = self.component(mask)
        if comp != mask:
          
            g = self.grundy(comp) ^ self.grundy(mask & ~comp)
        else:
            seen = set()
            for i in bits(mask):
                seen.add(self.grundy(mask & ~self.kill[i]))
            g = 0
            while g in seen:  
                g += 1
        self.memo[mask] = g
        return g