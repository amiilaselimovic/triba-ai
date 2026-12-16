import random


class RandomPlayer:
    def __init__(self, seed=None, tries=1000):
        self.rng = random.Random(seed)
        self.tries = tries

    def choose_move(self, board):
        free = board.free_points()
        if len(free) < 3:
            return None
       
        for _ in range(self.tries):
            a, b, c = self.rng.sample(free, 3)
            if board.is_legal(a, b, c):
                return (a, b, c)
       
        moves = board.legal_moves()
        if not moves:
            return None
        return self.rng.choice(moves)