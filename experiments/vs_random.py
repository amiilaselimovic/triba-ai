"""Eksperiment: AI igrac protiv slucajnog igraca.

Pokretanje (iz glavnog foldera projekta):
    python -m experiments.vs_random 6 6 1000
    python -m experiments.vs_random 20 20 1000 --workers 4

Partija broj i (0, 1, 2, ...) koristi seed i. U parnim partijama AI je prvi,
u neparnim drugi, pa je tacno pola partija u svakoj ulozi.

Rezultati:
    experiments/results/vs_random_RxC.csv   jedan red po partiji
    experiments/results/losses_RxC/         svaki poraz kao JSON koji se
                                            moze otvoriti u aplikaciji (Ucitaj)
Ako se skripta prekine (Ctrl + C), ponovno pokretanje nastavlja gdje je stala.
"""
import argparse
import csv
import json
import os
import time
from multiprocessing import Pool

from triba.board import Board
from triba.players.ai_player import AIPlayer
from triba.players.random_player import RandomPlayer

RESULTS = os.path.join("experiments", "results")
FIELDS = ["game", "seed", "ai_first", "ai_won", "moves", "seconds",
          "max_move_seconds", "first_exact_move"]


def play_game(args):
    """Odigra jednu partiju. Vraca (red za CSV, lista poteza)."""
    rows, cols, game, nodes = args
    seed = game
    ai_first = game % 2 == 0
    board = Board(rows, cols)
    ai = AIPlayer(seed=seed, node_limit=nodes)
    rnd = RandomPlayer(seed=seed + 1_000_000)
    players = [ai, rnd] if ai_first else [rnd, ai]
    moves = []
    first_exact = ""   # redni broj poteza kad je AI prvi put igrao "tacno"
    max_move = 0.0
    start = time.perf_counter()
    turn = 0
    while True:
        player = players[turn]
        t0 = time.perf_counter()
        move = player.choose_move(board)
        if player is ai:
            max_move = max(max_move, time.perf_counter() - t0)
            if ai.last_mode == "tacno" and first_exact == "":
                first_exact = len(moves) + 1
        if move is None:
            break  # igrac na potezu nema poteza i gubi
        board.play(*move)
        moves.append(move)
        turn = 1 - turn
    ai_won = players[turn] is not ai
    row = {
        "game": game, "seed": seed, "ai_first": int(ai_first),
        "ai_won": int(ai_won), "moves": len(moves),
        "seconds": round(time.perf_counter() - start, 3),
        "max_move_seconds": round(max_move, 3),
        "first_exact_move": first_exact,
    }
    return row, moves


def done_games(path):
    """Brojevi partija koje su vec u CSV fajlu (za nastavak poslije prekida)."""
    if not os.path.exists(path):
        return set()
    with open(path, newline="") as f:
        return {int(r["game"]) for r in csv.DictReader(f)}


def summary(path):
    """Ispise rezultat posebno za AI kao prvi i kao drugi igrac."""
    with open(path, newline="") as f:
        data = list(csv.DictReader(f))
    for first, name in ((1, "prvi"), (0, "drugi")):
        part = [r for r in data if int(r["ai_first"]) == first]
        if not part:
            continue
        wins = sum(int(r["ai_won"]) for r in part)
        avg = sum(float(r["seconds"]) for r in part) / len(part)
        worst = max(float(r["max_move_seconds"]) for r in part)
        print(f"  AI {name}: {wins}/{len(part)} pobjeda ({100 * wins / len(part):.1f} %), "
              f"prosjecno {avg:.1f} s po partiji, najduzi potez {worst:.2f} s")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("rows", type=int)
    parser.add_argument("cols", type=int)
    parser.add_argument("games", type=int)
    parser.add_argument("--workers", type=int, default=1,
                        help="koliko partija igra paralelno (broj jezgara)")
    parser.add_argument("--nodes", type=int, default=20000,
                        help="najvise pozicija po pretrazi (node_limit AI igraca)")
    args = parser.parse_args()

    os.makedirs(RESULTS, exist_ok=True)
    name = f"{args.rows}x{args.cols}"
    csv_path = os.path.join(RESULTS, f"vs_random_{name}.csv")
    loss_dir = os.path.join(RESULTS, f"losses_{name}")
    os.makedirs(loss_dir, exist_ok=True)

    done = done_games(csv_path)
    todo = [(args.rows, args.cols, g, args.nodes)
            for g in range(args.games) if g not in done]
    print(f"{name}: {len(done)} partija vec odigrano, ostalo {len(todo)}")

    new_file = not os.path.exists(csv_path)
    start = time.perf_counter()
    with open(csv_path, "a", newline="") as f, Pool(args.workers) as pool:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        for count, (row, moves) in enumerate(pool.imap_unordered(play_game, todo), 1):
            writer.writerow(row)
            f.flush()  # odmah na disk, da prekid ne izgubi rezultate
            if not row["ai_won"]:
                game_file = os.path.join(loss_dir, f"partija_{row['game']}.json")
                with open(game_file, "w") as g:
                    json.dump({"rows": args.rows, "cols": args.cols, "removed": [],
                               "moves": moves, "seed": row["seed"],
                               "ai_first": row["ai_first"]}, g)
                print(f"  PORAZ u partiji {row['game']} -> {game_file}")
            if count % 50 == 0 or count == len(todo):
                print(f"  {count}/{len(todo)} partija, {time.perf_counter() - start:.0f} s")
    summary(csv_path)


if __name__ == "__main__":
    main()
