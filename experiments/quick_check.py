"""Brza provjera: AI protiv slucajnog igraca.

Pokretanje: python -m experiments.quick_check 10 10 20
(redovi, kolone, broj partija za svaku ulogu)
"""
import sys
import time

from triba.board import Board
from triba.players.ai_player import AIPlayer
from triba.players.random_player import RandomPlayer


def play_game(rows, cols, ai_first, seed):
    """Vraca True ako AI pobijedi."""
    board = Board(rows, cols)
    ai = AIPlayer(time_limit=0.2, seed=seed)
    rnd = RandomPlayer(seed=seed + 10000)
    players = [ai, rnd] if ai_first else [rnd, ai]
    turn = 0
    while True:
        move = players[turn].choose_move(board)
        if move is None:
            break
        board.play(*move)
        turn = 1 - turn
    loser = players[turn]
    return loser is not ai


def main():
    rows, cols, games = (int(x) for x in sys.argv[1:4])
    for ai_first in (True, False):
        start = time.perf_counter()
        wins = sum(play_game(rows, cols, ai_first, seed) for seed in range(games))
        role = "prvi" if ai_first else "drugi"
        print(f"{rows} x {cols}, AI {role}: {wins}/{games} pobjeda, "
              f"{time.perf_counter() - start:.0f} s")


if __name__ == "__main__":
    main()