"""Chaos fortress tower (stand-in for the big bunker): masonry keep with two bands, crowned by four claws, two lesser towers, kneed legs, blade pylons, idols, cages.

Scale in the game 12 / 15.9 = .755. "build": court, masonry course by course, legs, claws, pylons, brackets, idols. "study": fire swells in the basins of the three crowns and behind the
arrow slits. It makes no units and has no movement of its own."""
from common_chaos_tower import *
from staged import *

K = SKit("chaos", "bld_tower")
C.LOW = True
materials(K, .8, .95)
cool(K, .8, .80)
tower_mats(K, .8, 3.15, 1.75)
fires(K, k=.8)
count = watch(K, globals())
F0 = .42                                                      # floor of the court


def octa(a, c):
    """Octagon with the straight sides a out and corners c along them."""
    return [(a, -c), (a, c), (c, a), (-c, a), (-a, c), (-a, -c), (-c, -a), (c, -a)]


def base():
    out = [Vector(p) for p in octa(5.44, 2.29)]
    K.plate(out, [(.10, -.10, "dark"), (0, -.06, "oldgold"), (0, .16, "oldgold"), (.05, .20, "oldgold"), (.06, .20, "iron"), (.20, .30, "iron"), (.24, .40, "iron"), (.72, .50, "iron"), (.76, .56, "iron"), (.90, .56, "iron"), (.95, F0, "court")], .02, 1)
    sides = [(out[i], out[(i + 1) % 8]) for i in range(8)]
    for k, (a, b) in enumerate(sides):
        c, u = (a + b) / 2, (b - a).normalized()
        o = Vector((u.y, -u.x))
        L = (b - a).length
        with K.at(T(c.x, c.y, 0), rz(degrees(atan2(o.y, o.x)))):   # x outwards, y along the side
            for y in (-L * .34, 0, L * .34):                  # peaks of the golden edge
                with K.at(T(-.005, y, .10), SIDE):
                    K.prism([(-.24, -.02), (.24, -.02), (0, .24)], -.02, .045, "gold", 0)
            for y in (-L * .17, L * .17):                     # joints and plates of the walk
                K.box((-.50, y, .455), (.46, .05, .03), "dark", 0, ry(6))
            K.box((-.24, 0, .345), (.10, L * .92, .04), "ash", 0, ry(30))
            C.studs(K, [(-.62, y, .50) for y in (-L * .42, L * .42)], .05, "ash")
            if k in (0, 4):                                   # louvres under the idols
                for i in range(6):
                    K.box((-.12, -.62 + i * .25, .27), (.20, .15, .12), "dark", 0, ry(38))
            m = 5
            for i in range(m):                                # golden thorns round the court
                nail(K, (-.83, (i + .5 - m / 2) * L * .165, .52), (.25, 0, 1), .46, .10, "gold", 5)
            # cracked golden inlay along the wall of the court
            rng = random.Random(k + 5)
            y = -L * .38
            while y < L * .34:
                w = rng.uniform(.30, .85)
                x0, x1 = -1.02, -rng.uniform(1.15, 1.75)
                K.prism([(x0, y), (x0, y + w - .05), (x1, y + w * rng.uniform(.6, .95)), (x1 - .08, y + w * rng.uniform(.1, .4))][::-1], F0 - .02, F0 + rng.uniform(.025, .045), "oldgold", 0)
                y += w
    rng = random.Random(3)
    for k in range(10):                                       # loose slabs of the floor
        a = rng.uniform(0, 2 * pi); r = rng.uniform(1.9, 3.7); q = rng.uniform(.3, .55)
        K.box((r * cos(a), r * sin(a), F0 + .01), (q, q * rng.uniform(.6, 1), .06), "court", .0, rz(degrees(a) + rng.uniform(-20, 20)))


def bricks(cx, cy, r, z0, z1, n, seed, keep=lambda a: True):
    """Single stones that stand out of the wall."""
    rng = random.Random(seed)
    for k in range(n):
        a, z = rng.uniform(0, 2 * pi), z0 + (z1 - z0) * (k + rng.random()) / n
        if not keep(a):
            continue
        with K.at(T(cx, cy, z), rz(degrees(a))):
            K.box((r, 0, 0), (.07 + rng.random() * .05, rng.uniform(.30, .52), .19), "block", 0, rz(rng.uniform(-2, 2)))


def hoop(cx, cy, r, z, h=.08, n=24):
    with K.at(T(cx, cy, 0)):
        K.revolve([(r - .06, z - h / 2), (r + .035, z - h / 2), (r + .06, z), (r + .035, z + h / 2), (r - .06, z + h / 2)], "gold", n, caps=False)


def slits(cx, cy, r, where, name):
    """Arrow slits (direction, height, length): dark at rest; the fire behind them comes through while the building studies."""
    K.part(name, (cx, cy, 0))
    K.key("study", name, (0, {}), (2.6, dict(size=(1.075, 1.075, 1))), (3.4, dict(size=(1.075, 1.075, 1))), (6, {}))
    K.aside.add(name)
    for a, z, h in where:
        with K.at(T(cx, cy, z), rz(a)):
            K.box((r - .03, 0, 0), (.16, .25, h), "dark", 0)
            K.box((r - .01, 0, -h / 2 - .03), (.18, .40, .09), "block", 0)
            K.box((r - .01, 0, h / 2 + .04), (.18, .36, .11), "block", 0)
            with K.on(name):
                K.box((r - .07, 0, 0), (.09, .13, h - .14), "forge", 0)


def basin(name, c, r, up):
    """Fire under the floor of a crown."""
    rift(K, name, c, r, up=up, clip="study", secs=6, n=16)
    u = (0, 0, up)
    K.key("study", name, (0, dict(move=u, size=(.45, .45, 1))), (2.6, dict(move=u, turn=40)), (3.4, dict(move=u, turn=40)), (6, dict(move=u, size=(.45, .45, 1))))


def band(cx, cy, r, z0, z1, n):
    """Blood-red band of panels between golden hoops."""
    with K.at(T(cx, cy, 0)):
        K.revolve([(r - .1, z0), (r + .05, z0), (r + .05, z1), (r - .1, z1)], "blood", 24, caps=False)
        w = 2 * pi * r / n
        for M in radial(n, 0):
            with K.at(M):
                K.box((r + .06, 0, (z0 + z1) / 2), (.10, w * .20, z1 - z0 - .08), "gored", 0)
        for k, M in enumerate(radial(n, 180 / n)):
            with K.at(M):
                K.box((r + .035, 0, z0 + (z1 - z0) * .68), (.12, w * .62, (z1 - z0) * .40), "blood", 0)
                K.box((r + .03, 0, z0 + (z1 - z0) * .24), (.11, w * .56, (z1 - z0) * .28), "blood" if k % 3 else "gored", 0)


def keep_():
    R = 1.46
    K.revolve([(1.62, .30, "iron"), (1.62, .62, "iron"), (R + .04, .74, "iron"), (R, .80), (R, 2.65)], "stone", 24)
    for a, b in zip(KEEP, KEEP[1:] + (11.06,)):                # one drum of masonry on the other
        K.revolve([(R, a + .004), (R, b)], "stone", 24)
    slits(0, 0, R, [(22.5 + 45 * k, 6.45, 1.05) for k in range(8)] + [(a, 9.28, .62) for a in (45, 90, 135, 225, 270, 315)], "slits0")
    basin("fire0", (0, 0, 10.98), .80, .19)
    bricks(0, 0, R - .01, .9, 7.6, 22, 1); bricks(0, 0, R - .01, 8.95, 10.35, 8, 2)
    for z in (2.65, 5.10, 9.70):
        hoop(0, 0, R, z)
    band(0, 0, R + .03, 7.72, 8.78, 18); hoop(0, 0, R + .06, 7.72, .09); hoop(0, 0, R + .06, 8.80, .09)
    band(0, 0, R + .05, 10.48, 11.40, 18); hoop(0, 0, R + .08, 10.46, .09)
    K.revolve([(R - .1, 11.30), (1.66, 11.30, "gold"), (1.69, 11.38, "gold"), (1.66, 11.46, "gold"), (1.62, 11.48), (1.34, 11.74), (1.22, 11.74), (1.18, 11.66), (1.12, 11.20, "court"), (.02, 11.12, "court")], "blood", 24, caps=False)
    for M in radial(14, 0):                                    # segments of the crown, ribs of its floor
        with K.at(M):
            K.box((1.48, 0, 11.63), (.34, .07, .05), "gored", 0, ry(43))
    for M in radial(8, 0):
        with K.at(M):
            K.box((.62, 0, 11.17), (.86, .07, .06), "gored", 0)
    K.revolve([(.30, 11.10), (.30, 11.22), (.22, 11.26), (.004, 11.26)], "gored", 8)


def lesser(sy):
    r, cy = 1.09, sy * 3.15
    with K.at(T(0, cy, 0)):
        K.revolve([(1.20, .30, "iron"), (1.20, .58, "iron"), (r + .03, .66, "iron"), (r, .70), (r, 1.98)], "stone", 24)
        for a, b in zip(LESS, LESS[1:] + (6.2,)):
            K.revolve([(r, a + .004), (r, b)], "stone", 24)
    slits(0, cy, r, [(sy * 90 + a, 5.10, .80) for a in (-80, -40, 0, 40, 80)], f"slits{sy}")
    basin(f"fire{sy}", (0, cy, 6.42), .62, .155)
    bricks(0, cy, r - .01, .8, 5.9, 12, 7 + sy, lambda a: sin(a) * sy > -.5)
    for z in (1.98, 4.08):
        hoop(0, cy, r, z, .075, 20)
    band(0, cy, r + .02, 6.12, 6.78, 14); hoop(0, cy, r + .05, 6.10, .075, 20)
    with K.at(T(0, cy, 0)):
        K.revolve([(r - .1, 6.72), (1.24, 6.72, "gold"), (1.26, 6.78, "gold"), (1.24, 6.84, "gold"), (1.20, 6.86), (.98, 7.04), (.88, 7.04), (.84, 6.6, "court"), (.02, 6.54, "court")], "blood", 24, caps=False)
        for M in radial(6, 0):
            with K.at(M):
                K.box((.46, 0, 6.58), (.62, .06, .05), "gored", 0)


def arm():
    """Bracket over the idol with the hanging cage (drawn along +x)."""
    K.box((1.56, 0, 9.62), (.30, .62, 1.0), "iron", .05)
    C.studs(K, [(1.70, y, z) for y in (-.22, .22) for z in (9.25, 10.0)], .06, "ash", (1, 0, 0))
    with K.at(UP):
        K.prism([(1.55, 9.24), (2.02, 9.24), (2.16, 9.46), (2.62, 9.54), (2.76, 9.74), (3.90, 9.82), (4.02, 9.86), (4.16, 10.24), (3.92, 10.24), (3.78, 10.08), (1.55, 10.08)], -.17, .17, "iron", .03)
        for s in (1, -1):
            with K.at(scale(1, 1, s), T(0, 0, .17)):
                jag(K, [(1.78, 9.98), (3.70, 9.98)], ((0, .25), (0, .6)), side=1, size=.14, w=.09)
                jag(K, [(1.78, 9.42), (2.00, 9.62), (2.45, 9.70)], (), w=.055)
    K.box((2.75, 0, 10.10), (2.0, .22, .07), "slate", .02)
    K.ring((3.72, 0, 9.78), .11, .035, "dark", (0, 1, 0), 8, 4)
    with K.at(T(3.72, 0, 0)):
        cage(K, 9.70, 8.62)


def shrine(figure):
    """Round blood-red plinths, or the idols on them, looking outwards."""
    for M in (Matrix(), rz(180)):
        with K.at(M, T(3.42, 0, 0)), one(K):
            if figure:
                with K.at(rz(90), T(0, .05, F0 + .92)):
                    idol(K)
                continue
            K.revolve([(1.42, F0 - .05), (1.42, F0 + .10), (1.36, F0 + .17), (1.20, F0 + .17), (1.17, F0 + .12), (1.10, F0 + .16), (.78, F0 + .52), (.76, F0 + .58)], "idol", 24, caps=False)
            for M2 in radial(20, 0):
                with K.at(M2):
                    K.box((.98, 0, F0 + .34), (.42, .04, .03), "idol", 0, ry(48))
            K.revolve([(.5, F0 + .50), (.98, F0 + .66), (1.02, F0 + .74), (.96, F0 + .84), (.80, F0 + .84), (.76, F0 + .92), (.02, F0 + .95)], "idol", 20)


KEEP, LESS = (2.65, 5.10, 7.70, 9.70), (1.98, 4.08)            # where one drum ends and the next begins
over = lambda z, cuts: sum(z > q + .06 for q in cuts)
with pieces(K, "court", 0, .09, sink=1.8, dur=.09):
    base()
with pieces(K, "keep", .09, .47, lambda c: (over(c.z, KEEP + (11.0,)),), out=0, up=2.4, dur=.055):
    keep_()
with pieces(K, "less", .16, .50, lambda c: (over(c.z, LESS + (6.0,)), c.y > 0), out=0, up=2.0, dur=.05):
    for sy in (1, -1):
        lesser(sy)
with pieces(K, "leg", .48, .60, sectors(4, start=45), out=1.2, up=1.4, tilt=8, dur=.055):
    for M in radial(4, 45):
        with K.at(M, T(.32, 0, F0 - .02), scale(1.18)), one(K):
            node_leg(K)
with pieces(K, "claw", .58, .78, lambda c: (abs(c.y) < 1.6, c.y > 0, c.x > 0, abs(c.y) > 3.15), out=.9, up=1.6, tilt=10, dur=.05):
    for M in radial(4, 45):
        with K.at(M, T(.27, 0, 11.30), scale(.85, .80, .735)), one(K):
            gen_leg(K)
    for sy in (1, -1):
        for M in radial(4, 45):
            with K.at(T(0, sy * 3.15, 0), M, T(.28, 0, 6.85), scale(.74, .70, .63)), one(K):
                gen_leg(K, True)
with pieces(K, "pylon", .66, .84, sectors(8), out=1.2, up=1.2, tilt=8, dur=.05):
    for a in (45, 135, 225, 315, 90, 270):
        with K.at(rz(a), scale(1, 1, 1.075)), one(K):
            pylon(K)
with pieces(K, "plinth", .56, .64, lambda c: c.x > 0, sink=2.2, dur=.05):
    shrine(False)
with pieces(K, "arm", .78, .86, lambda c: c.x > 0, out=1.6, up=.6, dur=.05):
    for M in (Matrix(), rz(180)):
        with K.at(M), one(K):
            arm()
with pieces(K, "idol", .84, .93, lambda c: c.x > 0, out=.5, up=2.0, dur=.055):
    shrine(True)
show_tally(K, count)
finish(K, tris=(2000, 42310))
