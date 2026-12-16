import sys

from triba.board import Board
from triba.players.random_player import RandomPlayer


def main():
    rows = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    cols = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0

    board = Board(rows, cols)
    players = [RandomPlayer(seed), RandomPlayer(seed + 1)]
    turn = 0  

    while True:
        move = players[turn].choose_move(board)
        if move is None:
            print(f"Igrac {turn + 1} nema poteza i gubi. Pobjednik: igrac {2 - turn}.")
            break
        board.play(*move)
        print(f"Potez {len(board.triangles)}: igrac {turn + 1} igra {move}")
        turn = 1 - turn

    print()
    print(board)


if __name__ == "__main__":
    main()