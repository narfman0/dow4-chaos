"""Chaos dreadclaw: five-sided drop pod standing on five long claws, copper chimney, golden stars and skulls. The whole pod leans a little.
Construction: it falls from the sky with its claws spread, lands on its belly, the claws close and lift it, the armour of the five sides folds down and up again over the glow behind."""
from common_chaos import *
import common_chaos as C
from common_chaos_turret import apart, ember
from staged import *

K = SKit("chaos", "bld_dreadclaw")
materials(K, 1.15, .94)
cool(K, .8, .82)
K.mat("copper", (142, 70, 52), low=(84, 36, 28), high=(232, 164, 130), rough=.4, metal=.3, scale=1.6, extra=lambda n, l, c: nodes_mix(n, l, c, (78, 40, 34), 2.4, .5, .62, .7, 12, .4, .8))
K.mat("sooty", (78, 72, 67), low=(50, 44, 40), high=(168, 160, 152), rough=.5, metal=.2, scale=1.4, extra=lambda n, l, c: nodes_mix(n, l, c, (58, 46, 40), 1.8, .52, .64, .7, 12, .4, .8))
K.mat("chip", (172, 164, 160), low=(110, 98, 94), high=(222, 218, 214), rough=.5, metal=.2, scale=3, extra=lambda n, l, c: nodes_mix(n, l, c, (48, 40, 40), 3.6, .47, .53, 1, 10, 1.0, .75))
fires(K, k=1.3)
count = watch(K, globals())
A = radians(36)
LEV = [(6.24, .90), (5.25, 1.40), (4.10, 1.79), (3.45, 1.95), (2.92, 1.80), (2.45, 1.62)]


def R(z):
    for (za, a), (zb, b) in zip(LEV, LEV[1:]):
        if z >= zb:
            return a + (b - a) * (za - z) / (za - zb)
    return LEV[-1][1]


def H(z):                                                    # half width of a face: leaves the slot for the claw
    return (R(z) * sin(A) - .235) / cos(A)


def P(u, z, h=0.0):
    """Point on a face: u -1..1 across, z height, h above the armour."""
    s = (R(z - .05) - R(z + .05)) / .10                      # outward slope
    n = Vector((1, 0, s)).normalized()
    b = max(0, abs(u) - .52) / .48 * .20
    q = Vector((R(z) - b, u * H(z), z)) + n * h
    if b:
        q.y += math.copysign(h * .35, u)
    return q


def slab(us, rows, th, mat, base=-.05):
    """Armour sheet lying on a face; rows = list of functions z(u) from the bottom edge to the top edge."""
    n, m = len(us), len(rows)
    V = [P(u, f(u), th) for f in rows for u in us] + [P(u, f(u), base) for f in rows for u in us]
    k = n * m
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)]
    B = [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, m)] + [(i, m - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(m - 2, 0, -1)]
    ix = [j * n + i for i, j in B]
    F += [tuple(q + k for q in f[::-1]) for f in F] + [(ix[i], ix[i - 1], ix[i - 1] + k, ix[i] + k) for i in range(len(ix))]
    K.emit([tuple(v) for v in V], F, mat, smooth=False)


def line(us, zs, h=.07, w=.05, mat="ash", t=.035):
    pts = [P(u, z, h) for u, z in zip(us, zs)]
    K.sweep(pts, [(-w / 2, -.03), (w / 2, -.03), (w / 2, t * .6), (0, t), (-w / 2, t * .6)], mat, up=(1, 0, .4))


def on(u, z, h=0.0):
    """Frame on a face: z outwards, y up the slope."""
    s = (R(z - .05) - R(z + .05)) / .10
    n = Vector((1, 0, s)).normalized()
    y = Vector((-s, 0, 1)).normalized()
    x = y.cross(n)
    M = Matrix((x, y, n)).transposed().to_4x4()
    M.translation = P(u, z, h)
    return M


def lerpf(U, Z):
    def f(u):
        for (a, za), (b, zb) in zip(zip(U, Z), zip(U[1:], Z[1:])):
            if u <= b + 1e-9:
                return za + (zb - za) * (u - a) / (b - a)
        return Z[-1]
    return f


U = [-1, -.64, -.58, -.36, -.20, 0, .20, .36, .58, .64, 1]
SEAM = lerpf(U, [4.88, 4.88, 5.04, 5.04, 4.74, 4.74, 4.74, 5.04, 5.04, 4.88, 4.88])
LOWS = lerpf([-1, -.52, 0, .52, 1], [3.74, 3.60, 3.36, 3.60, 3.74])


def hull():
    L = []
    for z, _r in LEV + [(2.30, 1.5)]:
        r = R(z) if z > 2.4 else 1.50
        row = []
        for k in range(5):
            M = rz(72 * k - 90)
            h = (r * sin(A) - .235) / cos(A)
            c = r * cos(A) + h * sin(A)                      # reach along the claw plane
            for x, y in ((r - .20, -h), (r, -h * .52), (r, h * .52), (r - .20, h)):
                row.append(tuple(M @ Vector((x, y, z))))
            for s in (-1, 1):                                # bottom of the claw's slot
                d = max(.42, c - .52)
                row.append(tuple(M @ (Vector((cos(A), sin(A), 0)) * d + Vector((-sin(A), cos(A), 0)) * s * .20 + Vector((0, 0, z)))))
        L.append(row)
    K.loft(L[::-1], "dark")
    K.revolve([(.7, 1.62, "dark"), (1.28, 1.62, "dark"), (1.62, 1.84, "dark"), (1.72, 2.02, "slate"), (1.72, 2.34, "slate"), (1.5, 2.44, "slate")], "slate", 5, start=-54)
    K.revolve([(.20, 1.36, "dark"), (.30, 1.40), (.34, 1.66), (.2, 1.7)], "slate", 8)


def face(k):
    """One side: upper armour and skirt belong to the pod, the sheet with the star between them opens (joint plate<k>)."""
    top = lambda u: 6.20
    sheet = f"plate{k}"
    g = .055
    slab(U, [lambda u: SEAM(u) + .035, lambda u: 5.30, lambda u: 5.75, top], .055, "iron")
    with K.on(sheet):
        slab(U, [lambda u: LOWS(u) + .035, lambda u: 4.12, lambda u: 4.45, lambda u: SEAM(u) - .035], .055, "iron")
    for s in (1, -1):                                        # skirt in two halves
        us = [s * u for u in ((.03, .28, .52, .76, 1) if s > 0 else (1, .76, .52, .28, .03))]
        slab(us, [lambda u: 2.95, lambda u: 3.18, lambda u: 3.32 if abs(u) < .3 else 3.45, lambda u: LOWS(u) - .035], .05, "iron")
    # raised seams that catch the light
    for s in (1, -1):
        line([s * .30, s * .52, s * .55], [6.18, 5.60, 5.10], g, .06)
        line([s * .97] * 4, [6.1, 5.4, 4.9, 4.86], g - .01, .07)
        line([s * u for u in (.98, .66, .60, .38, .22, .0)], [SEAM(u) + .07 for u in (.98, .66, .60, .38, .22, 0)], g, .055)
        line([s * .05, s * .05], [3.28, 2.98], g, .05)
        with K.on(sheet):
            line([s * .55, s * .54, s * .52], [4.84, 4.2, 3.68], g, .06)
            line([s * .97] * 4, [4.80, 4.2, 3.9, 3.80], g - .01, .07)
            line([s * u for u in (.98, .52, .0)], [LOWS(u) + .06 for u in (.98, .52, 0)], g, .055)
        with K.at(on(s * .47, 4.96, .06)):                   # hinge
            K.box((0, 0, .02), (.17, .30, .08), "slate", .02)
            K.box((0, 0, .06), (.08, .34, .05), "ash", 0)
        for u, z in ((.20, 6.05), (.88, 5.9), (.88, 5.15), (.46, 5.25), (.24, 4.62), (.86, 4.70), (.62, 4.55), (.86, 3.92), (.40, 3.72), (.62, 3.82), (.86, 3.60), (.30, 3.36), (.86, 3.1), (.2, 3.08)):
            with K.on(sheet if LOWS(u) < z < SEAM(u) else "pod"), K.at(on(s * u, z, .055)):
                C.studs(K, [(0, 0, 0)], .034, "ash")
        for i in range(4):                                   # soot louvres at the lower corners
            with K.at(on(s * .78, 3.16 + i * .10, .05)):
                K.box((0, 0, .0), (.26, .045, .05), "dark", 0)
    with K.on(sheet):
        with K.at(on(0, 4.58, .055)):                        # eye slit
            K.box((0, 0, .0), (.46, .16, .06), "slate", .02)
            K.box((0, 0, .03), (.36, .06, .03), "dark", 0)
        with K.at(on(0, 4.06, .05)):
            C.star8(K, .37, "gold", .10, ring=False, w=.13)
            K.revolve([(.07, .06), (.07, .14), (.004, .19)], "gold", 8)
    for z in (3.95, 4.30, 4.62):                             # grate behind the sheet, within its thickness
        with K.at(on(0, z, .012)):
            K.box((0, 0, 0), (1.72 * H(z), .07, .05), "dark", 0)
    # roll of ribbed bundles in the belt
    r, z = 1.76, 2.68
    hw = .80
    n = 18
    for a, b, q, m in ((-hw, hw, .235, "sooty"),):
        K.cyl((r, a, z), (r, b, z), q * .92, "dark", n=n, bevel=0)
        for i in range(n):                                   # ribs
            t = 2 * pi * (i + .5) / n
            if cos(t) > -.4:
                K.box((r + q * cos(t), 0, z + q * sin(t)), (.05, 2 * hw - .02, .07), "ash" if i % 2 else "sooty", 0, ry(-degrees(t)))
    for y in (-.76, -.26, .26, .76):
        K.cyl((r, y - .06, z), (r, y + .06, z), .285, "ash" if abs(y) < .5 else "iron", n=10, bevel=.015)
    for s in (1, -1):
        with K.at(T(1.70, s * .98, 2.70)):
            K.loft([[(-.24, -.12, -.24), (.22, -.12, -.20), (.22, .12, -.20), (-.24, .12, -.24)], [(-.24, -.14, .0), (.30, -.14, .06), (.24, .14, .06), (-.24, .14, 0)], [(-.24, -.10, .24), (.02, -.10, .26), (.02, .10, .26), (-.24, .10, .24)]], "iron")
    for i in range(5):                                       # studded base
        K.box((1.40, -.72 + i * .36, 2.18), (.12, .20, .20), "iron", .02)
    K.box((1.38, 0, 1.98), (.12, 1.86, .06), "iron", 0)


def crown():
    for k in range(5):
        with K.at(rz(72 * k - 90)):
            K.box((.90, 0, 6.27), (.24, .92, .17), "iron", .035, ry(14))
            K.box((.90, 0, 6.36), (.10, .74, .04), "ash", 0, ry(14))
            for y in (-.19, .19):                              # rounded ribbed cushions
                for d, w in ((-.055, .075), (.055, .075)):
                    K.sweep([(.80, y + d, 6.36), (.74, y + d, 6.58), (.62, y + d, 6.72), (.44, y + d, 6.74)], [(-w / 2, -.07), (w / 2, -.07), (w / 2, .05), (0, .08), (-w / 2, .05)], "sooty", up=(1, 0, .3))
                K.box((.70, y, 6.42), (.20, .24, .08), "slate", .02)
            K.box((.62, 0, 6.50), (.10, .10, .30), "dark", 0)
            C.studs(K, [(.71, 0, 6.42)], .05, "ash", (1, 0, .4))
    K.revolve([(.95, 6.05, "dark"), (.95, 6.26, "dark"), (.72, 6.34, "slate"), (.66, 6.60, "slate"), (.46, 6.62, "slate")], "slate", 5, start=-54, caps=False)
    K.revolve([(.52, 6.42), (.52, 6.74), (.58, 6.78), (.585, 6.90), (.55, 6.925), (.47, 6.925), (.44, 6.88), (.43, 6.45, "dark"), (.01, 6.45, "dark")], "copper", 5, start=-54)
    for M in radial(5, -54):
        with K.at(M):
            K.box((.555, 0, 6.66), (.07, .10, .44), "copper", .02)
        with K.at(M, rz(36)):
            K.box((.445, 0, 6.60), (.04, .34, .10), "copper", .015)
    for M in radial(15, 0):
        with K.at(M):
            K.box((.25, 0, 6.47), (.30, .028, .10), "slate", 0)
    K.revolve([(.10, 6.45), (.10, 6.54), (.004, 6.64)], "ash", 4)


OUT = [(2.33, 4.80), (2.52, 4.36), (2.73, 3.40), (2.90, 2.46)]


def claw():
    """Radial frame: x outwards."""
    w = .135
    UP = rx(90)
    # strut
    K.sweep([(.70, 0, 6.14), (1.02, 0, 6.02), (1.50, 0, 5.74), (1.90, 0, 5.45)], [(-.17, -.10), (.17, -.10), (.17, .05), (.12, .09), (-.12, .09), (-.17, .05)], "sooty", up=(.3, 0, 1))
    K.box((1.10, 0, 6.03), (.09, .38, .10), "iron", .02, ry(30)); K.box((1.50, 0, 5.80), (.09, .38, .10), "iron", .02, ry(33))
    # pad with bolt, louvres and the skull
    with K.at(T(1.93, 0, 5.38), ry(-21)):                   # local z runs up the pad, x outwards
        K.box((0, 0, 0), (.52, .38, .98), "iron", .05)
        for s in (1, -1):
            with K.at(rx(90), scale(1, 1, s), T(0, 0, .19)):
                K.box((0, 0, .0), (.40, .80, .05), "slate", .015)
                K.revolve([(.15, -.02), (.15, .07), (.12, .10), (.095, .10), (.085, .05, "dark"), (.004, .05, "dark")], "ash", 8, start=22.5)
                C.studs(K, [(x, y, .025) for x in (-.15, .15) for y in (-.33, .33)], .03, "ash")
        K.box((.27, 0, .22), (.08, .30, .46), "slate", .015)
        for i in range(5):
            K.box((.31, 0, .05 + i * .085), (.05, .26, .045), "ash", 0, ry(25))
        K.box((.265, 0, -.24), (.07, .32, .40), "iron", .02)
        C.skull(K, (.30, 0, -.24), .29, (1, 0, .1), "gold")
        K.box((0, 0, -.52), (.40, .32, .10), "dark", .02)
    # shin
    with K.at(UP):
        K.prism([(1.45, 5.0), (2.20, 5.0)] + OUT + [(2.90, 2.10), (1.95, 2.10), (1.62, 2.75), (1.62, 4.0)], -w, w, "slate", .02)
    def flat(s):
        K.prism([(1.70, 4.75), (2.02, 4.75), (2.18, 4.25), (2.38, 2.60), (2.02, 2.60), (1.74, 3.0)], -.03, .045, "iron", .015)   # smooth inner plate
        K.sweep([(2.08, 4.82, 0), (2.25, 4.25, 0), (2.44, 2.60, 0)], [(-.035, -.02), (.035, -.02), (.035, .05), (0, .07), (-.035, .05)], "ash")
        q = lambda t, d: Vector(spline([Vector((x, y, 0)) for x, y in OUT], t)).to_2d() - Vector((d, 0))
        T_ = [0, .16, .30, .52, .66, .86, 1.0]               # worn hazard blocks along the outer edge
        for i, (a, b) in enumerate(zip(T_, T_[1:])):
            k = .05
            K.prism([q(b - .012, .015), q(a + .012, .015), q(min(1, a + .012 + k), .33 + .06 * a), q(min(1, b - .012 + k * (b < 1)), .33 + .06 * b)][::-1], -.02, .035 if i % 2 else .05, ("hide", "chip", "hide", "iron", "hide", "chip")[i], 0)
        C.studs(K, [(1.84, 4.55, .045), (1.92, 2.8, .045), (2.26, 2.8, .045), (1.80, 3.6, .045)], .03, "ash")
        K.prism([(2.02, 2.54), (2.94, 2.54), (2.98, 2.10), (2.78, 1.96), (2.50, 2.12), (2.0, 1.98)], -.03, .08, "iron", .025)       # collar
        for i in range(4):
            K.box((2.22, 2.20 + i * .075, .08), (.24, .035, .03), "dark", 0)
        C.studs(K, [(2.46, 2.42, .08), (2.86, 2.42, .08), (2.86, 2.18, .08)], .032, "ash")
        for x, z in ((2.14, 1.82), (2.66, 1.84)):             # latches
            with K.at(T(x, z, .10), rz(-24)):
                K.tube([(0, -.17, 0), (0, .20, 0)], .028, "ash", 6, 1)
                for y in (-.17, .0, .20):
                    K.box((0, y, -.02), (.12, .06, .10), "ash", .012)
    for s in (1, -1):
        with K.at(UP, scale(1, 1, s), T(0, 0, w)):
            flat(s)
    # spike foot with ridged edges
    E = [((1.95, 2.12), (2.90, 2.12), .13), ((1.93, 1.72), (2.95, 1.70), .125), ((2.35, 1.12), (3.02, 1.10), .10), ((2.78, .50), (3.10, .48), .065), ((3.08, .0), (3.17, -.02), .035)]
    K.loft([[(a[0], -d * .35, a[1]), ((a[0] * .62 + b[0] * .38), -d * 1.1, a[1]), (b[0] - .02, -d, b[1]), (b[0], 0, b[1]), (b[0] - .02, d, b[1]), ((a[0] * .62 + b[0] * .38), d * 1.1, a[1]), (a[0], d * .35, a[1])] for a, b, d in E[::-1]], "sooty")
    K.loft([[(x - .05, -h, z), (x + .015, -h, z), (x + .035, 0, z), (x + .015, h, z), (x - .05, h, z)] for x, z, h in ((3.165, .0, .04), (3.10, .48, .07), (3.02, 1.10, .10), (2.95, 1.70, .125), (2.92, 2.08, .13))], "ash")
    # collar cap on the outer edge
    K.box((2.93, 0, 2.30), (.12, .44, .42), "iron", .03, ry(-8))
    C.studs(K, [(2.985, y, z) for y in (-.14, .14) for z in (2.18, 2.42)], .035, "ash", (1, 0, 0))
    for t in (.12, .42, .72):                                 # outer edge blocks
        p = spline([Vector((x, 0, z)) for x, z in OUT], t)
        K.box(tuple(p), (.05, .22, .34), "iron", .02, ry(-12 - 12 * (1 - t)))


# ---- how it comes down ------------------------------------------------------------------------------------------------
HP, LEG, PHI = 5.6, math.hypot(1.67, 5.6), math.degrees(math.atan2(1.67, 5.6))       # a claw: hip at (1.5, 5.6), length to its tip, angle from the plumb line
drop = lambda th: LEG * cos(radians(PHI)) - LEG * cos(radians(PHI + th))                 # so much lower stands the pod on claws that are spread by th
SPREAD = 29.0
DOWN = drop(SPREAD)
FALL, LIFT = .13, (.20, .44)
soft = lambda u: u * u * (3 - 2 * u)


def falling():
    P_ = [(0, dict(move=(0, 0, 25), size=NO)), (.05, dict(move=(0, 0, 25)))]
    P_ += [(FALL * BT * i / 10, dict(move=(0, 0, 25 - (25 + DOWN) * (i / 10) ** 1.7))) for i in range(1, 11)]
    P_ += [((FALL + .012) * BT, dict(move=(0, 0, .09 - DOWN))), ((FALL + .028) * BT, dict(move=(0, 0, -DOWN)))]
    for i in range(13):
        t = LIFT[0] + (LIFT[1] - LIFT[0]) * i / 12
        P_.append((t * BT, dict(move=(0, 0, -drop(SPREAD * (1 - soft(i / 12)))))))
    K.key("build", "pod", *P_, ease=False)


def clawing(name):
    q = lambda a: dict(turn=a, axis=(0, -1, 0))
    P_ = [(0, q(44)), (.10 * BT, q(44)), (FALL * BT, q(SPREAD + 3)), ((FALL + .028) * BT, q(SPREAD))]
    P_ += [((LIFT[0] + (LIFT[1] - LIFT[0]) * i / 12) * BT, q(SPREAD * (1 - soft(i / 12)))) for i in range(13)]
    K.key("build", name, *P_, ease=False)


lean = Vector((-.0535, .0188, 1)).normalized()
K.part("pod")
falling()
with K.at(T(.15, -.05, 0), Vector((0, 0, 1)).rotation_difference(lean).to_matrix().to_4x4()):
    with K.on("pod"):
        hull(); crown()
    with ember(K, "em_crown", (0, 0, 6.36), (0, 0, .255), lo=.6, under="pod", flash=.90):
        K.revolve([(.40, 6.34, "rift"), (.40, 6.36, "rift"), (.22, 6.365, "rift"), (.01, 6.37, "glow")], "rift", 5, start=-54)
    for k in range(5):
        o = (0, 2, 4, 1, 3)[k]
        with K.at(rz(72 * k - 90)):
            K.part(f"plate{k}", P(0, 3.40, .0)); K.under(f"plate{k}", "pod")
            q = lambda a: dict(turn=a, axis=(0, 1, 0))
            a, b = .43 + .035 * o, .68 + .035 * o
            K.key("build", f"plate{k}", (0, {}), (a * BT, {}), ((a + .05) * BT, q(50)), (b * BT, q(46)), ((b + .06) * BT, {}))
            K.key("study", f"plate{k}", (0, q(4)), (3, q(21)), (6, q(4)))
            K.part(f"heat{k}", P(0, 4.2)); K.under(f"heat{k}", "pod"); K.aside.add(f"heat{k}")
            out = dict(move=(.118, 0, .02))
            K.key("build", f"heat{k}", (0, {}), (.40 * BT, {}), (.42 * BT, out), (.90 * BT, out), (.94 * BT, {}))
            K.key("study", f"heat{k}", (0, out), (6, out))
            with K.on(f"heat{k}"):
                slab([-.84, -.5, 0, .5, .84], [lambda u: 3.80, lambda u: 4.12, lambda u: 4.45, lambda u: 4.72, lambda u: 4.98], -.085, "rift", base=-.14)
            with K.at(on(0, 4.58, .055)):
                with ember(K, f"em_eye{k}", (0, 0, -.05), (0, 0, .107), lo=(.999), under=f"plate{k}", flash=.91):
                    K.box((0, 0, -.05), (.40, .09, .02), "glow", 0)
            with K.on("pod"):
                face(k)
        with K.at(rz(72 * k - 54)):
            K.part(f"claw{k}", (1.5, 0, HP)); K.under(f"claw{k}", "pod")
            clawing(f"claw{k}")
            with K.on(f"claw{k}"):
                claw()
show_tally(K, count)
apart(K)
finish(K, tris=(2000, 45000))
