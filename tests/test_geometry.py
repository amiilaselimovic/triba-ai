from triba.geometry import cross, collinear, on_segment, segments_touch, lattice_points


def test_cross_smjer():
    assert cross((0, 0), (1, 0), (0, 1)) > 0
    assert cross((0, 0), (0, 1), (1, 0)) < 0
    assert cross((0, 0), (1, 1), (2, 2)) == 0


def test_collinear():
    assert collinear((0, 0), (1, 1), (3, 3))
    assert collinear((2, 0), (2, 5), (2, 9))
    assert not collinear((0, 0), (1, 0), (0, 1))


def test_on_segment():
    assert on_segment((1, 1), (0, 0), (2, 2))      # sredina
    assert on_segment((0, 0), (0, 0), (2, 2))      # kraj
    assert not on_segment((3, 3), (0, 0), (2, 2))  # na pravoj, ali van duzi
    assert not on_segment((1, 0), (0, 0), (2, 2))  # van prave


def test_duzi_se_sijeku():
    assert segments_touch((0, 0), (2, 2), (0, 2), (2, 0))


def test_duzi_se_ne_dodiruju():
    assert not segments_touch((0, 0), (0, 2), (1, 0), (1, 2))  # paralelne
    assert not segments_touch((0, 0), (1, 1), (2, 2), (3, 3))  # ista prava, razmak


def test_dodir_krajem():
    assert segments_touch((0, 0), (1, 1), (1, 1), (2, 0))


def test_kraj_na_sredini_druge_duzi():
    assert segments_touch((0, 0), (0, 4), (0, 2), (3, 2))


def test_kolinearno_preklapanje():
    assert segments_touch((0, 0), (0, 3), (0, 2), (0, 5))


def test_lattice_points():
    assert lattice_points((0, 0), (2, 4)) == [(0, 0), (1, 2), (2, 4)]
    assert lattice_points((0, 0), (1, 2)) == [(0, 0), (1, 2)]
    assert lattice_points((3, 3), (0, 0)) == [(3, 3), (2, 2), (1, 1), (0, 0)]
    assert lattice_points((0, 5), (0, 2)) == [(0, 5), (0, 4), (0, 3), (0, 2)]