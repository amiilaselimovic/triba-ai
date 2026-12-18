import csv
import time
from pathlib import Path

from triba.board import Board
from triba.players.solver import Solver

SIZES = [(2, 2), (2, 3), (3, 3), (2, 4), (3, 4), (4, 4), (2, 5), (3, 5), (4, 5), (3, 6)]
OUT = Path(__file__).parent / "results" / "solve_small.csv"


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    rows_out = []
    for rows, cols in SIZES:
        board = Board(rows, cols)
        solver = Solver()
        start = time.perf_counter()
        first_wins = solver.wins(board)
        winning = solver.winning_moves(board)
        seconds = time.perf_counter() - start
        total = len(board.legal_moves())
        winner = "prvi" if first_wins else "drugi"
        print(f"{rows} x {cols}: pobjedjuje {winner}, dobitnih prvih poteza "
              f"{len(winning)} od {total}, pozicija {solver.nodes}, {seconds:.1f} s")
        rows_out.append([rows, cols, winner, len(winning), total, solver.nodes, round(seconds, 2)])

    with open(OUT, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["redovi", "kolone", "pobjednik", "dobitni_prvi_potezi",
                         "svi_prvi_potezi", "pozicije", "sekunde"])
        writer.writerows(rows_out)
    print(f"Rezultati snimljeni u {OUT}")


if __name__ == "__main__":
    main()