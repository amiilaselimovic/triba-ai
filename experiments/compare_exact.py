"""Poredjenje potpune pretrage i Grundy brojeva na praznoj tabli.

Pokretanje (iz glavnog foldera projekta):
    python -m experiments.compare_exact 4 5
"""
import sys
import time

from triba.board import Board
from triba.players.graph import GraphSolver, build_graph
from triba.players.solver import Solver


def main():
    rows, cols = int(sys.argv[1]), int(sys.argv[2])
    board = Board(rows, cols)

    start = time.perf_counter()
    solver = Solver()
    wins = solver.wins(board)
    print(f"potpuna pretraga: prvi {'pobjedjuje' if wins else 'gubi'}, "
          f"pozicija {solver.nodes}, {time.perf_counter() - start:.1f} s")

    start = time.perf_counter()
    moves = board.legal_moves()
    graph = GraphSolver(build_graph(moves))
    value = graph.grundy((1 << len(moves)) - 1)
    print(f"Grundy brojevi:   prvi {'pobjedjuje' if value else 'gubi'}, "
          f"pozicija {graph.nodes}, {time.perf_counter() - start:.1f} s")


if __name__ == "__main__":
    main()
