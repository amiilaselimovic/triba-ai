from triba.board import Board
from triba.players.random_player import RandomPlayer


def test_vraca_dozvoljen_potez():
    b = Board(6, 6)
    move = RandomPlayer(seed=1).choose_move(b)
    assert b.is_legal(*move)


def test_isti_seed_isti_potez():
    b = Board(6, 6)
    assert RandomPlayer(seed=7).choose_move(b) == RandomPlayer(seed=7).choose_move(b)


def test_nema_poteza_vraca_none():
    b = Board(2, 2)
    b.play((0, 0), (0, 1), (1, 0))
    assert RandomPlayer(seed=1).choose_move(b) is None


def test_cijela_partija_zavrsi():
    b = Board(5, 5)
    p = RandomPlayer(seed=3)
    while True:
        move = p.choose_move(b)
        if move is None:
            break
        b.play(*move)
    assert not b.has_move()