
def position_key(board):

    return frozenset(tuple(sorted(t)) for t in board.triangles)


class Solver:
    def __init__(self):
        self.memo = {}   
        self.nodes = 0   

    def wins(self, board):
        """True ako igrac na potezu pobjedjuje uz savrsenu igru."""
        key = position_key(board)
        if key in self.memo:
            return self.memo[key]
        self.nodes += 1
        result = False
        for move in board.legal_moves():
            child = board.copy()
            child.play(*move)
            if not self.wins(child):  
                result = True
                break
        self.memo[key] = result
        return result

    def winning_moves(self, board):
        
        result = []
        for move in board.legal_moves():
            child = board.copy()
            child.play(*move)
            if not self.wins(child):
                result.append(move)
        return result