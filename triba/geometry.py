from math import gcd


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def collinear(a, b, c):
    return cross(a, b, c) == 0


def on_segment(p, a, b):
    if cross(a, b, p) != 0:
        return False
    return (min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
            and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))


def _sign(x):
    return (x > 0) - (x < 0)


def segments_touch(a, b, c, d):
    d1 = _sign(cross(c, d, a))
    d2 = _sign(cross(c, d, b))
    d3 = _sign(cross(a, b, c))
    d4 = _sign(cross(a, b, d))

    if d1 * d2 < 0 and d3 * d4 < 0:
        return True

    if d1 == 0 and on_segment(a, c, d):
        return True
    if d2 == 0 and on_segment(b, c, d):
        return True
    if d3 == 0 and on_segment(c, a, b):
        return True
    if d4 == 0 and on_segment(d, a, b):
        return True
    return False


def lattice_points(a, b):
    dr = b[0] - a[0]
    dc = b[1] - a[1]
    g = gcd(abs(dr), abs(dc))
    if g == 0:
        return [a]
    step_r = dr // g
    step_c = dc // g
    return [(a[0] + k * step_r, a[1] + k * step_c) for k in range(g + 1)]