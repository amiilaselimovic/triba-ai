"""Eksperiment 5.3: kako se snaga AI igraca mijenja s brojem pozicija po potezu.

Pokretanje:
    python -m experiments.strength 10 10 40 --workers 15

AI s ogranicenjem N pozicija igra protiv osnovnog AI igraca (20000 pozicija).
Pola partija N igra prvi, pola drugi. Ovim se obrazlaze izbor 20000 za 5.1.

Rezultati: experiments/results/strength_RxC.csv
"""
import argparse
import csv
import os
import time
from multiprocessing import Pool

from experiments.odd_boards import play
from triba.board import Board
from triba.players.ai_player import AIPlayer

RESULTS = os.path.join("experiments", "results")
BASE = 20000
BUDGETS = [500, 2000, 5000, 20000, 100000]


def task(args):
    rows, cols, nodes, game = args
    tested = AIPlayer(seed=game, node_limit=nodes)
    base = AIPlayer(seed=game + 1_000_000, node_limit=BASE)
    tested_first = game % 2 == 0
    first, second = (tested, base) if tested_first else (base, tested)
    start = time.perf_counter()
    moves = play(Board(rows, cols), first, second)
    first_won = len(moves) % 2 == 1
    tested_won = first_won == tested_first
    return nodes, game, int(tested_first), int(tested_won), round(time.perf_counter() - start, 2)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("rows", type=int)
    parser.add_argument("cols", type=int)
    parser.add_argument("games", type=int, help="partija za svaki N")
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    os.makedirs(RESULTS, exist_ok=True)

    tasks = [(args.rows, args.cols, n, g) for n in BUDGETS for g in range(args.games)]
    with Pool(args.workers) as pool:
        results = list(pool.imap(task, tasks))
    path = os.path.join(RESULTS, f"strength_{args.rows}x{args.cols}.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["nodes", "game", "tested_first", "tested_won", "seconds"])
        w.writerows(results)
    print(f"{args.rows} x {args.cols}, protivnik: AI s {BASE} pozicija")
    for n in BUDGETS:
        part = [r for r in results if r[0] == n]
        first = [r for r in part if r[2]]
        second = [r for r in part if not r[2]]
        print(f"  N = {n:6}: {sum(r[3] for r in part)}/{len(part)} pobjeda "
              f"(kao prvi {sum(r[3] for r in first)}/{len(first)}, "
              f"kao drugi {sum(r[3] for r in second)}/{len(second)}), "
              f"prosjecno {sum(r[4] for r in part) / len(part):.1f} s po partiji")


if __name__ == "__main__":
    main()
