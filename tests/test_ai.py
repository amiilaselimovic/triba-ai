from triba.board import Board
from triba.players.ai_player import AIPlayer, thin_triangle, symmetry_move
from triba.players.graph import build_graph, GraphSolver
from triba.players.random_player import RandomPlayer
from triba.players.solver import Solver


def test_graf_se_slaze_sa_solverom():
    for rows, cols in [(2, 3), (3, 3), (2, 4), (3, 4)]:
        b = Board(rows, cols)
        moves = b.legal_moves()
        g = GraphSolver(build_graph(moves)).grundy((1 << len(moves)) - 1)
        assert (g != 0) == Solver().wins(b)


def test_graf_poslije_poteza():
    b = Board(4, 4)
    b.play((0, 0), (0, 1), (1, 1))
    moves = b.legal_moves()
    g = GraphSolver(build_graph(moves)).grundy((1 << len(moves)) - 1)
    assert (g != 0) == Solver().wins(b)


def test_simetrija_prvi_potez():
    b = Board(5, 6)
    assert symmetry_move(b) == thin_triangle(b)


def test_simetrija_kopira_protivnika():
    b = Board(5, 7)
    b.play(*thin_triangle(b))
    b.play((0, 0), (0, 1), (1, 0))
    assert symmetry_move(b) == ((0, 6), (0, 5), (1, 6))


def test_simetrija_ne_vazi_na_parnoj_tabli():
    assert symmetry_move(Board(6, 6)) is None


def test_ai_vraca_dozvoljen_potez():
    b = Board(8, 8)
    move = AIPlayer(seed=1).choose_move(b)
    assert b.is_legal(*move)


def test_ai_nalazi_dobitni_potez():
    b = Board(3, 4)
    move = AIPlayer(seed=1, use_symmetry=False).choose_move(b)
    assert move in Solver().winning_moves(b)


def test_ai_isti_seed_isti_potez():
    b = Board(6, 6)
    assert AIPlayer(seed=5).choose_move(b) == AIPlayer(seed=5).choose_move(b)


def test_ai_pobjedjuje_slucajnog_na_neparnoj_tabli():
    for seed in range(3):
        b = Board(5, 5)
        players = [AIPlayer(seed=seed), RandomPlayer(seed=seed)]
        turn = 0
        while True:
            move = players[turn].choose_move(b)
            if move is None:
                break
            b.play(*move)
            turn = 1 - turn
        assert turn == 1  



def test_node_limit_je_ponovljiv():
    # Sa node_limit isti seed mora dati istu partiju, bez obzira na brzinu racunara
    def partija():
        b = Board(6, 6)
        players = [AIPlayer(seed=3, node_limit=2000), RandomPlayer(seed=4)]
        moves = []
        while True:
            m = players[len(moves) % 2].choose_move(b)
            if m is None:
                return moves
            b.play(*m)
            moves.append(m)
    assert partija() == partija()