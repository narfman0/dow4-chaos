"""Shared by the generator and the power node: blades, ribbed ducts, jagged trims."""
import common_chaos as C
from common_chaos import *

UP = rx(90)                                                   # local (x, y) -> (radius, height), z -> -y


def jag(K, path, teeth=(), w=.085, h=.05, z=.0, side=1, size=.16, mat="gold"):
    """Flat gold trim along (radius, height) points with thorns on it; teeth = (segment, share along it)."""
    K.sweep([(x, y, z) for x, y in path], [(-w / 2, -.03), (w / 2, -.03), (w / 2, h * .55), (0, h), (-w / 2, h * .55)], mat)
    for i, t in teeth:
        a, b = Vector(path[i]), Vector(path[i + 1])
        d = (b - a).normalized()
        p = a.lerp(b, t)
        C.tooth(K, p, (d.y * side, -d.x * side), size, mat, z)


def mirror_sides(K, w, f):
    """f() drawn on both flat sides of a leg of half thickness w (local xy = radius, height; z = outwards)."""
    for s in (1, -1):
        with K.at(UP, scale(1, 1, s), T(0, 0, w)):
            f(s)


def blade(K, foot, tip, wf, wt, t=.075, back="slate"):
    """Broad golden blade standing in the radial plane from foot to tip (radius, height), dark spine on its inner edge."""
    a, b = Vector(foot), Vector(tip)
    d = (b - a).normalized()
    q = Vector((-d.y, d.x))                                  # towards the axis
    P = [a - d * wf * .10, b - d * wt * .1, b + q * wt, a + q * wf + d * wf * .45]
    N = [P[1].lerp(P[2], .80), P[2], P[3], P[0].lerp(P[3], .84)]
    with K.at(UP):
        K.prism([(p.x, p.y) for p in N], -t * 1.35, t * 1.35, back, .02)          # dark inner spine
        K.prism([(p.x, p.y) for p in (P[1] - d * .02, P[2] - d * .02, P[2] + d * .05, P[1] + d * .05)], -t * 1.3, t * 1.3, back, 0)
        G = [P[0], P[1], N[0], N[3]]
        K.prism([(p.x, p.y) for p in G], -t, t, "gold", .03)
        for s in (1, -1):                                    # raised outer rail, sunk field, notches along the spine
            K.prism([(p.x, p.y) for p in (P[0], P[1], P[1].lerp(P[2], .20), P[0].lerp(P[3], .20))], *sorted((s * t * .8, s * t * 1.6)), "gold", .02)
            K.prism([(p.x, p.y) for p in (P[0], P[0].lerp(P[3], .84), P[0].lerp(P[3], .84) + d * .10, P[0] + d * .10)], *sorted((s * t * .8, s * t * 1.5)), "gold", 0)
            for u in (.24, .46, .70, .88):
                m = N[3].lerp(N[0], u)
                K.prism([(m.x + q.x * .02, m.y + q.y * .02), (m.x + d.x * .20 + q.x * .02, m.y + d.y * .20 + q.y * .02), (m.x + d.x * .07 - q.x * .10, m.y + d.y * .07 - q.y * .10)], *sorted((s * t * .8, s * t * 1.25)), "rust", 0)


def duct(K, pts, r=.15, mat="duct", n=7, pitch=1.0, mouths=True):
    """Ribbed ground duct."""
    P = [Vector(p) for p in pts]
    L = sum((b - a).length for a, b in zip(P, P[1:]))
    m = max(4, int(L / (r * pitch)))
    C_ = [spline(P, i / m) for i in range(m + 1)]
    out, rs = [], []
    for i in range(m):
        a, b = C_[i], C_[i + 1]
        out += [a.lerp(b, .08), a.lerp(b, .72), a.lerp(b, .80)]
        rs += [r, r, r * .84]
    out.append(C_[-1]); rs.append(r)
    K.tube(out, rs, mat, n, len(out) - 1)
    for a, b in ((C_[0], C_[1]), (C_[-1], C_[-2])) if mouths else ():          # dark mouth
        d = (a - b).normalized()
        K.cyl(a - d * .02, a + d * .012, r * .74, "dark", n=n, bevel=0)


def duct_mats(K, s):
    K.mat("duct", (98, 86, 79), low=(64, 55, 51), high=(158, 143, 133), rough=.6, scale=2 * s, extra=lambda n, l, c: nodes_mix(n, l, c, (70, 58, 54), 2.4 * s, .52, .62, .6, 10, .6, .7))
    K.mat("olive", (104, 100, 84), low=(70, 66, 56), high=(168, 162, 140), rough=.55, metal=.15, scale=1.6 * s, extra=lambda n, l, c: nodes_mix(n, l, c, (62, 58, 50), 2.6 * s, .5, .62, .7, 12, .4, .8))
