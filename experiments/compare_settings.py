"""Poredjenje postavki AI igraca protiv slucajnog igraca.

Pokretanje (iz glavnog foldera projekta):
    python -m experiments.compare_settings 10 10 200 --free 30
    python -m experiments.compare_settings 6 6 200 --moves 1000
    python -m experiments.compare_settings 7 7 200 --no-symmetry

Bez dodatnih opcija koriste se izabrane postavke (200 tacaka, 500 poteza,
simetrija ukljucena). Seedovi su isti kao u vs_random: AI ima seed i, slucajni
igrac i + 1 000 000, a u parnim partijama AI je prvi.
"""
import argparse
from multiprocessing import Pool

from triba.board import Board
from triba.players.ai_player import AIPlayer
from triba.players.random_player import RandomPlayer


def play_game(args):
    """Odigra jednu partiju. Vraca (AI prvi, AI pobijedio, slobodne tacke na kraju)."""
    rows, cols, game, free, moves, symmetry, nodes = args
    board = Board(rows, cols)
    ai = AIPlayer(seed=game, exact_free=free, exact_moves=moves,
                  use_symmetry=symmetry, node_limit=nodes)
    rnd = RandomPlayer(seed=game + 1_000_000)
    players = [ai, rnd] if game % 2 == 0 else [rnd, ai]
    turn = 0
    while True:
        move = players[turn].choose_move(board)
        if move is None:
            break  # igrac na potezu nema poteza i gubi
        board.play(*move)
        turn = 1 - turn
    return game % 2 == 0, players[turn] is not ai, len(board.free_points())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("rows", type=int)
    p.add_argument("cols", type=int)
    p.add_argument("games", type=int)
    p.add_argument("--free", type=int, default=200)
    p.add_argument("--moves", type=int, default=500)
    p.add_argument("--no-symmetry", action="store_true")
    p.add_argument("--nodes", type=int, default=20000)
    p.add_argument("--workers", type=int, default=4)
    a = p.parse_args()
    jobs = [(a.rows, a.cols, i, a.free, a.moves, not a.no_symmetry, a.nodes)
            for i in range(a.games)]
    with Pool(a.workers) as pool:
        results = pool.map(play_game, jobs, chunksize=2)
    first = [won for is_first, won, _ in results if is_first]
    second = [won for is_first, won, _ in results if not is_first]
    left = sum(r[2] for r in results) / len(results)
    print(f"{a.rows} x {a.cols}, tacke <= {a.free}, potezi <= {a.moves}, "
          f"simetrija {'ne' if a.no_symmetry else 'da'}: "
          f"prvi {sum(first)}/{len(first)}, drugi {sum(second)}/{len(second)}, "
          f"ukupno {sum(first) + sum(second)}/{len(results)}, "
          f"slobodnih tacaka na kraju u prosjeku {left:.1f}")


if __name__ == "__main__":
    main()
