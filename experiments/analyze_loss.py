"""Analiza jednog poraza: gdje je AI igrac pogrijesio?

Pokretanje:
    python -m experiments.analyze_loss experiments/results/losses_6x6/partija_136.json

Za svaki potez AI igraca ispise koliko je dozvoljenih poteza bilo i da li je
pozicija prije poteza bila dobitna (D) ili gubitna (G) za AI, tacnom pretragom.
Prvi potez kod kojeg je pozicija bila dobitna, a poslije poteza je dobitna za
protivnika, je greska AI igraca. Pozicije s previse poteza se preskacu (?).
"""
import json
import sys
import time

from triba.board import Board
from triba.players.graph import build_graph, GraphSolver, TimeUp

MAX_MOVES = 1500     # vece pozicije se ne racunaju tacno
SECONDS = 60         # najvise ovoliko sekundi po poziciji


def status(board):
    """'D' ako igrac na potezu pobjedjuje uz savrsenu igru, 'G' ako gubi, '?' ako ne znamo."""
    moves = board.legal_moves(limit=MAX_MOVES)
    if moves is None:
        return "?", f">{MAX_MOVES}"
    if not moves:
        return "G", 0
    solver = GraphSolver(build_graph(moves), deadline=time.perf_counter() + SECONDS)
    try:
        g = solver.grundy((1 << len(moves)) - 1)
    except TimeUp:
        return "?", len(moves)
    return ("D" if g != 0 else "G"), len(moves)


def main():
    with open(sys.argv[1]) as f:
        data = json.load(f)
    board = Board(data["rows"], data["cols"], [tuple(p) for p in data["removed"]])
    moves = [tuple(tuple(p) for p in m) for m in data["moves"]]
    ai_turn = 0 if data.get("ai_first", 1) else 1
    print(f"Tabla {data['rows']} x {data['cols']}, AI je "
          f"{'prvi' if ai_turn == 0 else 'drugi'} igrac, {len(moves)} poteza")
    mistake = None
    for i, move in enumerate(moves):
        if i % 2 == ai_turn:
            before, n = status(board)
            after_board = board.copy()
            after_board.play(*move)
            after, _ = status(after_board)   # status za protivnika poslije poteza
            note = ""
            if before == "D" and after == "D":
                note = "  <-- GRESKA: pozicija je bila dobitna, a potez je predaje"
                if mistake is None:
                    mistake = i + 1
            print(f"potez {i + 1:3}: AI {move}, poteza na tabli: {n}, "
                  f"AI prije: {before}, protivnik poslije: {after}{note}")
        board.play(*move)
    if mistake:
        print(f"Prva greska AI igraca: potez {mistake}.")
    else:
        print("Nije nadjena greska medju pozicijama koje su izracunate tacno.")


if __name__ == "__main__":
    main()
