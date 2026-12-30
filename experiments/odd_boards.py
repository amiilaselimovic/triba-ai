"""Eksperiment 5.2: table s neparnom dimenzijom (AI igra prvi).

Pokretanje:
    python -m experiments.odd_boards --workers 4

Dva dijela:
  A) Male table: u svakoj partiji, prije i poslije svakog poteza AI igraca,
     tacnom pretragom provjerimo poziciju. Potez je optimalan ako je pozicija
     bila dobitna i ostaje dobitna (protivnik poslije poteza gubi).
  B) Vece table: AI kao prvi igra protiv slucajnog igraca i protiv drugog
     AI igraca. Gledamo da li ikad izgubi.

Rezultati: experiments/results/odd_small.csv i experiments/results/odd_large.csv
"""
import argparse
import csv
import os
import time
from multiprocessing import Pool

from experiments.analyze_loss import status
from triba.board import Board
from triba.players.ai_player import AIPlayer
from triba.players.random_player import RandomPlayer

RESULTS = os.path.join("experiments", "results")
SMALL = [(2, 3), (3, 2), (3, 3), (2, 5), (3, 4), (4, 3), (2, 7), (3, 5), (5, 3), (3, 6), (4, 5)]
LARGE = [(5, 5), (5, 8), (7, 7), (7, 10), (9, 9), (8, 11), (11, 11), (15, 15)]


def play(board, first, second):
    """Odigra partiju do kraja. Vraca listu poteza; prvi gubi ako je broj poteza paran."""
    players = [first, second]
    moves = []
    while True:
        move = players[len(moves) % 2].choose_move(board)
        if move is None:
            return moves
        board.play(*move)
        moves.append(move)


def small_task(args):
    """Dio A: jedna partija na maloj tabli, s provjerom svakog poteza AI igraca."""
    rows, cols, seed, nodes = args
    board = Board(rows, cols)
    ai = AIPlayer(seed=seed, node_limit=nodes)
    rnd = RandomPlayer(seed=seed + 1_000_000)
    checked = optimal = unknown = 0
    turn = 0
    while True:
        player = ai if turn == 0 else rnd
        move = player.choose_move(board)
        if move is None:
            break
        if player is ai:
            before, _ = status(board)
            after_board = board.copy()
            after_board.play(*move)
            after, _ = status(after_board)
            if before == "?" or after == "?":
                unknown += 1
            else:
                checked += 1
                if before == "D" and after == "G":
                    optimal += 1
        board.play(*move)
        turn = 1 - turn
    ai_won = turn == 1  # na potezu je slucajni igrac i nema poteza
    return rows, cols, int(ai_won), checked, optimal, unknown


def large_task(args):
    """Dio B: AI prvi protiv zadanog protivnika na vecoj tabli."""
    rows, cols, opponent, seed, nodes = args
    ai = AIPlayer(seed=seed, node_limit=nodes)
    if opponent == "slucajni":
        other = RandomPlayer(seed=seed + 1_000_000)
    else:
        other = AIPlayer(seed=seed + 1_000_000, node_limit=nodes)
    start = time.perf_counter()
    moves = play(Board(rows, cols), ai, other)
    ai_won = len(moves) % 2 == 1  # neparan broj poteza: posljednji potez je odigrao prvi
    return rows, cols, opponent, seed, int(ai_won), len(moves), round(time.perf_counter() - start, 2)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--nodes", type=int, default=20000)
    parser.add_argument("--small-games", type=int, default=20)
    parser.add_argument("--random-games", type=int, default=100)
    parser.add_argument("--ai-games", type=int, default=20)
    args = parser.parse_args()
    os.makedirs(RESULTS, exist_ok=True)

    with Pool(args.workers) as pool:
        # ----- Dio A -----
        print("A) Male table, provjera svakog poteza tacnom pretragom")
        tasks = [(r, c, s, args.nodes) for r, c in SMALL for s in range(args.small_games)]
        totals = {}
        for r, c, won, checked, optimal, unknown in pool.imap(small_task, tasks):
            t = totals.setdefault((r, c), [0, 0, 0, 0, 0])
            for i, x in enumerate((1, won, checked, optimal, unknown)):
                t[i] += x
        with open(os.path.join(RESULTS, "odd_small.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["rows", "cols", "games", "ai_wins", "checked_moves",
                        "optimal_moves", "unknown_moves"])
            for (r, c), t in totals.items():
                w.writerow([r, c] + t)
                print(f"  {r} x {c}: {t[1]}/{t[0]} pobjeda, optimalnih poteza {t[3]}/{t[2]}"
                      + (f", neprovjereno {t[4]}" if t[4] else ""))

        # ----- Dio B -----
        print("B) Vece table, AI prvi protiv razlicitih protivnika")
        tasks = [(r, c, opp, s, args.nodes) for r, c in LARGE
                 for opp, n in (("slucajni", args.random_games), ("AI", args.ai_games))
                 for s in range(n)]
        rows_out = []
        for result in pool.imap(large_task, tasks):
            rows_out.append(result)
            if not result[4]:
                print(f"  PORAZ: {result[0]} x {result[1]} protiv {result[2]}, seed {result[3]}")
        with open(os.path.join(RESULTS, "odd_large.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["rows", "cols", "opponent", "seed", "ai_won", "moves", "seconds"])
            w.writerows(rows_out)
        for r, c in LARGE:
            for opp in ("slucajni", "AI"):
                part = [x for x in rows_out if x[:3] == (r, c, opp)]
                wins = sum(x[4] for x in part)
                print(f"  {r} x {c} protiv {opp}: {wins}/{len(part)} pobjeda")


if __name__ == "__main__":
    main()
