from triba.board import Board
from triba.players.solver import Solver, position_key


def test_bez_poteza_gubi():
    b = Board(2, 2)
    b.play((0, 0), (0, 1), (1, 0))
    assert not Solver().wins(b)


def test_2x2_prvi_pobjedjuje_svakim_potezom():
    b = Board(2, 2)
    s = Solver()
    assert s.wins(b)
    assert len(s.winning_moves(b)) == 4  


def test_3x3_prvi_pobjedjuje():
    assert Solver().wins(Board(3, 3))


def test_dobitni_potez_ostavlja_gubitnu_poziciju():
    b = Board(3, 4)
    s = Solver()
    for move in s.winning_moves(b):
        child = b.copy()
        child.play(*move)
        assert not s.wins(child)


def test_kljuc_ne_zavisi_od_redoslijeda():
    a = Board(4, 4)
    a.play((0, 0), (0, 1), (1, 0))
    a.play((3, 3), (3, 2), (2, 3))
    b = Board(4, 4)
    b.play((3, 3), (3, 2), (2, 3))
    b.play((0, 0), (0, 1), (1, 0))
    assert position_key(a) == position_key(b)


def test_memo_skracuje_pretragu():
    s = Solver()
    s.wins(Board(3, 4))
    nodes_first = s.nodes
    s.wins(Board(3, 4))  
    assert s.nodes == nodes_first



def tanki_srednji_trougao(rows, cols):
   
    if cols % 2 == 1:
        m = cols // 2
        return (0, m), (rows - 1, m - 1), (rows - 1, m + 1)
    m = rows // 2
    return (m, 0), (m - 1, cols - 1), (m + 1, cols - 1)


def test_neparne_table_srednji_trougao_je_dobitan():
    for rows, cols in [(2, 3), (3, 3), (2, 5), (3, 4), (3, 5), (5, 2), (4, 3)]:
        b = Board(rows, cols)
        b.play(*tanki_srednji_trougao(rows, cols))
        assert not Solver().wins(b), (rows, cols)