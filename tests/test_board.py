import pytest

from triba.board import Board


def test_prazna_tabla():
    b = Board(4, 4)
    assert len(b.free_points()) == 16
    assert b.triangles == []


def test_obican_potez():
    b = Board(4, 4)
    b.play((0, 0), (0, 1), (1, 0))
    assert len(b.triangles) == 1
    assert (0, 0) in b.dead and (0, 1) in b.dead and (1, 0) in b.dead


def test_tacke_na_stranici_postaju_mrtve():
    b = Board(5, 5)
    b.play((0, 0), (0, 4), (4, 0))
   
    assert (0, 2) in b.dead
   
    assert (2, 2) in b.dead
  
    assert b.is_free((1, 1))


def test_kolinearne_tacke_zabranjene():
    b = Board(4, 4)
    assert not b.is_legal((0, 0), (1, 1), (2, 2))


def test_zajednicki_vrh_zabranjen():
    b = Board(4, 4)
    b.play((0, 0), (0, 1), (1, 0))
    assert not b.is_legal((0, 0), (2, 2), (2, 3))


def test_vrh_na_tudjoj_stranici_zabranjen():
    b = Board(5, 5)
    b.play((0, 0), (0, 4), (4, 0))
    # (0,2) lezi na stranici, pa ne moze biti vrh
    assert not b.is_legal((0, 2), (2, 3), (3, 3))


def test_sjecenje_zabranjeno():
    b = Board(4, 4)
    b.play((0, 0), (2, 2), (0, 2))
    assert not b.is_legal((2, 0), (3, 3), (1, 3))


def test_sjecenje_van_tacke_mreze_zabranjeno():
    b = Board(4, 4)
    b.play((0, 0), (1, 1), (0, 1))
    assert not b.is_legal((1, 0), (0, 2), (3, 3))


def test_trougao_unutar_trougla_dozvoljen():
    b = Board(7, 7)
    b.play((0, 0), (0, 6), (6, 0))
    assert b.is_legal((1, 1), (1, 2), (2, 1))


def test_veliki_trougao_oko_malog_dozvoljen():
    b = Board(7, 7)
    b.play((1, 1), (1, 2), (2, 1))
    assert b.is_legal((0, 0), (0, 6), (6, 0))


def test_izbacena_tacka_ne_moze_biti_vrh():
    b = Board(4, 4, removed={(0, 0)})
    assert not b.is_legal((0, 0), (0, 1), (1, 0))


def test_stranica_smije_preko_izbacene_tacke():
    b = Board(4, 4, removed={(0, 1)})
    # stranica (0,0)-(0,2) prolazi preko izbacene tacke (0,1)
    assert b.is_legal((0, 0), (0, 2), (1, 0))


def test_play_odbija_nedozvoljen_potez():
    b = Board(4, 4)
    with pytest.raises(ValueError):
        b.play((0, 0), (1, 1), (2, 2))


def test_broj_poteza_mala_tabla():
    assert len(Board(2, 2).legal_moves()) == 4    
    assert len(Board(2, 3).legal_moves()) == 18   
    assert len(Board(3, 3).legal_moves()) == 76   


def test_copy_je_nezavisna():
    b = Board(4, 4)
    k = b.copy()
    k.play((0, 0), (0, 1), (1, 0))
    assert b.triangles == []
    assert len(k.triangles) == 1


def test_kraj_igre():
    b = Board(2, 2)
    b.play((0, 0), (0, 1), (1, 0))
    assert not b.has_move()