"""Chaos machine pit: spiked eight-sided foundry deck with the great arrows round the eye, rail track with two clamps, blade spire, daemon limbs.

Scale in the game 1.68. The deck's top lies at 1.47, a little under the floor the game's vehicles stand on (1.49); the lane to the front (x -3.8..3.8, y < 0) is free, a ramp leads down.
The eight arrows are leaves with their hinge on the outer edge: the clip "door" folds them down into the forge pit, the hub sinks and the lift grating (small inside the hub at
rest) spreads over it at 1.45. "work": the ground under the star and the slits of the plinth burn, the hub thumps and turns, the clamps run on their rails; "make": one arrow after the
other lights up; "study": eye and spire pulse. Everything that shines lies inside solids at rest."""
from common_chaos import *
import common_chaos as C
from staged import *

K = SKit("chaos", "bld_machine_pit", box=((-7.9, -6.8, -1.29), (5.45, 7.9, 7.33)))
materials(K, 1.05, .84, star=.9)
fires(K)
count = watch(K, globals())
wholes("skull hook thorn skull_pole eye_star", globals(), vars(C))
A8 = 1 / cos(radians(22.5))                                    # corner radius of an octagon of flat radius 1
O8 = lambda r: [Vector(v) for v in ngon(8, r * A8, 22.5)]
TOP, UP_ = 1.47, .67                                           # top of the deck; how much higher it lies than in the first version
FRONT_Y, FOOT_Y, LANE = 4.46, 6.67, 3.7                        # the ramp: begin, end, half width
BACK_LEFT = rz(-112.5)                                         # the rails, clamps and spire stand there now
T22 = math.tan(radians(22.5))


def in_lane(*p, x=3.9):
    """Would this point (local) stand in the way of a vehicle?"""
    q = K._m @ Vector(p)
    return abs(q.x) < x and q.y < .2


def outline(d, f):
    """Octagon of flat radius d whose front side lies at y = -f."""
    out = []
    for k in range(8):
        a, b = radians(45 * k), radians(45 * k + 45)
        p, q = (f if k == 6 else d), (f if k == 5 else d)
        w = sin(b - a)
        out.append(Vector(((p * sin(b) - q * sin(a)) / w, (q * cos(a) - p * cos(b)) / w)))
    return out


def deck():
    """Plinth with its cornice, cut off straight where the ramp begins; golden frame and wall of the pit."""
    S = [(.06, -.14, "gold"), (0, -.08, "gold"), (0, .24, "gold"), (.03, .29, "gold"), (.09, .31, "gold"), (.10, .29, "iron"), (.13, 1.0, "iron"), (.05, 1.04, "gold"), (.04, 1.15, "gold"),
         (.08, 1.19, "gold"), (.17, 1.21, "iron"), (.24, 1.35, "iron"), (.32, 1.43, "iron"), (.80, 1.455, "iron"), (.85, TOP, "slate"), (.93, TOP, "slate"), (.96, 1.41, "slate"), (1.0, 1.09, "dark"), (1.03, 1.09, "gore")]
    K.loft([[(p.x, p.y, z) for p in rounded(outline(5.36 - i, FRONT_Y - .13 * i / 1.03), .04, 1)] for i, z, _ in S], [m for _i, _z, m in S[1:]], caps=(False, False))
    K.plate(O8(4.33), [(.0, 1.07, "gold"), (.0, 1.23, "gold"), (.04, 1.27, "gold"), (.13, 1.27, "gold"), (.17, 1.21, "gold"), (.18, 1.14, "gore"), (.22, 1.12, "rust"), (.22, .62, "rust"), (.30, .58, "iron"), (.30, .40, "iron"), (.22, .36, "iron"), (.22, -.06, "rust")], .03, 1, cap=False)
    K.prism([(p.x, p.y) for p in O8(4.16)], -.08, .05, "dark", 0)
    for k, M in enumerate(radial(8, 22.5)):                    # ribs of the pit, they stand where the leaves leave a gap
        with K.at(M, rx(90)):
            K.prism([(4.46, .0), (3.72, .0), (3.80, .34), (4.02, .62), (4.06, 1.03), (4.46, 1.03)], -.12, .12, "slate", 0)
            K.box((4.03, .80, 0), (.10, .10, .34), "gold", 0)
    for k, M in enumerate(radial(8, 0)):
        with K.at(M):
            for y, q in ((-.85, .32), (0, .20), (.85, .32)):   # teeth over the pit's edge
                C.tooth(K, (4.22, y), (-1, 0), q, z=.50 + UP_)
            walls(k)


def leaves():
    """The star: eight leaves, each with its arrow, two floor plates and the rails along its seams."""
    for k, M in enumerate(radial(8, 0)):
        n = f"leaf{k}"
        with K.at(M):
            K.door(n, (4.09, 0, 1.11), turn=-54, axis=(0, 1, 0), at=(.04 + .05 * (k % 2), .70 + .05 * (k % 2)))
            j = [6, 5, 7, 4, 0, 3, 1, 2].index(k)
            a = .36 + (7 - j) * .022
            put(K, n, a, a + .05, move=(1.2, 0, 1.8), new=False)
        with K.at(M, T(0, 0, UP_)), K.on(n):
            w = lambda r: r * T22 - .008
            K.prism([(1.945, -w(1.945)), (4.085, -w(4.085)), (4.085, w(4.085)), (1.945, w(1.945))], .40, .455, "dark", 0)
            with K.at(T(1.95, 0, .50)):
                C.arrow3(K, 1.99, 1.70, .20, .10, neck=.46, stem=.56)
            for s in (1, -1):
                P = [(2.62, s * .98), (4.07, s * 1.50), (4.07, s * .30), (3.95, s * .30)]
                K.prism(P if s > 0 else P[::-1], .44, .515, "gore" if (k + s) % 3 else "slate", .02)
                with K.at(rz(-22.5 * s)):
                    P = [(2.10, s * .07), (4.37, s * .07), (4.25, s * .36), (3.3, s * .20), (2.10, s * .16)]
                    K.prism(P if s > 0 else P[::-1], .44, .60, "gold", .035)
                    with K.at(T(0, 0, .46)):
                        for x, y, q in ((2.45, .15, .24), (3.05, .17, .26), (3.75, .24, .34)):
                            C.tooth(K, (x, s * y), (.5, s), q)
        with K.at(M):
            # the fire under the star: a pane inside the leaf; after every blow of the hub it runs outwards through the floor
            f = f"seam{k}"
            K.part(f, (1.97, 0, 1.1))
            K.under(f, n)
            K.aside.add(f)
            up = lambda m, t: dict(move=(0, 0, m), turn=t, axis=(0, 1, 0))
            K.key("work", f, *[q for i in range(4) for q in ((2 * i, up(.028, -1.3)), (2 * i + .25, up(.105, .5)), (2 * i + .7, up(.10, 0)), (2 * i + 1.5, up(.095, 0)))], (8, up(.028, -1.3)))
            g = f"lamp{k}"                                     # the arrow's own light
            K.part(g, (2.0, 0, 1.2))
            K.under(g, n)
            K.aside.add(g)
            i = (k - 6) % 8
            off, on = dict(move=(0, 0, .068), size=NO), dict(move=(0, 0, .068))
            K.key("make", g, (0, off), (i, off), (i + .6, on), (8, on), ease=False)
        with K.at(M, T(0, 0, UP_)):
            with K.on(f):
                v = lambda r: r * T22 - .10
                K.prism([(1.98, -v(1.98)), (4.05, -v(4.05)), (4.05, v(4.05)), (1.98, v(1.98))], .41, .447, "rift", 0)
                with K.at(rz(22.5)):
                    K.box((3.22, 0, .425), (2.2, .11, .03), "glow", 0)
            with K.on(g), K.at(T(2.05, 0, .45)):
                C.arrow3(K, 1.63, 1.20, .222, .075, neck=.613, stem=.55, mat="glow")


def hub():
    """Thumps and turns in its shaft; its burning skirt shows when it is up."""
    K.part("seat", (0, 0, 1.0))
    K.key("door", "seat", (0, {}), (.10, {}), (.62, dict(move=(0, 0, -.64))), (.9, dict(move=(0, 0, -.64))))
    put(K, "seat", .55, .61, move=(0, 0, 2.2), new=False)
    K.part("hub", (0, 0, 1.0))
    K.under("hub", "seat")
    K.key("work", "hub", *[q for i in range(4) for q in ((2 * i, dict(turn=90 * i)), (2 * i + .8, dict(turn=90 * i)), (2 * i + 1.65, dict(move=(0, 0, .32), turn=90 * i + 90)), (2 * i + 1.8, dict(move=(0, 0, .32), turn=90 * i + 90)))], (8, dict(turn=360)))
    with K.on("hub"), K.at(T(0, 0, UP_)):
        K.plate(O8(1.92), [(0, .42, "dark"), (0, .80, "dark"), (.0, .86, "gored"), (.06, .97, "gored"), (.28, .97, "gored"), (.34, .88, "gored"), (.36, .84, "dark")], .03, 1, cap=False)
        K.plate(O8(1.90), [(.02, .02, "rift"), (0, .05, "rift"), (0, .45, "rift")], .03, 1, cap=False)
        K.prism([(p.x, p.y) for p in O8(1.66)], .79, .835, "dark", 0)
        K.revolve([(1.62, .84, "dark"), (1.60, .87, "dark"), (1.56, .90, "slate"), (.02, .97, "slate")], "slate", 32)
        for M in radial(8, 22.5):
            with K.at(M):
                K.box((1.10, 0, .935), (.92, .045, .045), "dark", .0, ry(2.5))
                K.box((1.86, 0, .92), (.20, .34, .12), "gored", .03)
                K.box((2.02, 0, .22), (.12, .20, .44), "dark", 0)
                C.studs(K, [(1.78, y, .95) for y in (-.55, -.32, .32, .55)], .045)
        with K.at(T(0, 0, .97)):
            C.eye_star(K, .60, h=.075)
    K.part("eye", (0, 0, 1.55))                                # fire that wells up round the eye
    K.under("eye", "hub")
    K.aside.add("eye")
    K.key("study", "eye", *[(1.5 * i, dict(move=(0, 0, .085), size=(s, s, 1))) for i, s in enumerate((.50, 1, .50, 1, .50))])
    rnd = random.Random(5)
    R = [1.34 * (1 + (.09 if i % 2 else -.09) + rnd.uniform(-.04, .04)) for i in range(20)]
    P = lambda q, z: [(R[i] * q * cos(pi * i / 10), R[i] * q * sin(pi * i / 10), z) for i in range(20)]
    with K.on("eye"):
        K.loft([P(1, 1.535), P(.74, 1.56), P(.30, 1.585)], ["rift", "rift"], caps=(True, True))


def lift():
    """Grating that carries the vehicle while the star is open. At rest it lies small inside the hub."""
    q = 1.60
    K.part("lift", (0, 0, 1.45))
    K.aside.add("lift")
    K.key("door", "lift", (0, {}), (.30, {}), (.80, dict(size=(q, q, 1))), (.9, dict(size=(q, q, 1))))
    R = lambda a, b, z0, z1, m: K.revolve([(a / q, z0), (b / q, z0), (b / q, z1), (a / q, z1), (a / q, z0)], m, 16, caps=False, start=11.25)
    with K.on("lift"):
        R(1.02, 1.26, 1.30, 1.45, "steel"); R(2.66, 2.96, 1.28, 1.45, "iron"); R(1.90, 2.02, 1.30, 1.44, "iron")
        for k, M in enumerate(radial(24, 7.5)):
            with K.at(M):
                K.box((1.96 / q, 0, 1.365), (1.5 / q, (.16 if k % 3 == 1 else .09) / q, .13), "slate" if k % 3 == 1 else "iron", 0)
                if k % 3 == 1:                                 # burning seams on the eight spokes
                    K.box((1.96 / q, 0, 1.425), (1.30 / q, .06 / q, .056), "glow", 0)
    K.part("chains")                                           # from the ribs to the plate; at rest they lie lower, under the star
    K.key("door", "chains", (0, {}), (.45, {}), (.85, dict(move=(0, 0, .55))), (.9, dict(move=(0, 0, .55))))
    with K.on("chains"):
        for M in radial(4, 22.5):
            with K.at(M):
                C.chain(K, [(4.05, 0, .40), (3.45, 0, .42), (2.84, 0, .80)], .30, "steel", .15)
    rift(K, "well", (0, 0, .36), 3.70, up=.05, n=24)


def side(k):
    """Edge of one side of the deck (looks along +x): thorns, hinges, skull rosette. Nothing in the lane of the vehicles."""
    clamped = k in (2, 4)
    for i in range(4):
        y = -1.36 + .907 * i
        if not in_lane(4.52, y, 0) and not (clamped and abs(y) < 1):
            spear4((4.52, y, 1.40), .80)
    for y in (-.90, .90):
        if in_lane(4.47, y, 0) or clamped:
            continue
        K.box((4.47, y, 1.47), (.34, .36, .13), "rust", .03)
        K.box((4.62, y, 1.52), (.12, .26, .09), "dark", .02)
        K.cyl((4.31, y - .15, 1.45), (4.31, y + .15, 1.45), .06, "steel", n=6)
    if not in_lane(4.93, 0, 0) and not clamped:
        with K.at(T(4.93, 0, 1.43), ry(3)):
            K.revolve([(.24, 0, "gold"), (.24, .045, "gold"), (.19, .07, "gold"), (.16, .03, "dark"), (.01, .03, "dark")], "gold", 10)
            C.skull(K, (0, 0, .09), .27, (.35, 0, 1), "gold", up=(-1, 0, 0))


def walls(k):
    """The wall of one side: burning slits between buttresses, gold teeth."""
    clamped = k in (2, 4)
    M, w0, w1, H = quad((5.26, -2.17, .30), (5.26, 2.17, .30), (5.23, -2.15, 1.0), (5.23, 2.15, 1.0))
    free = {y for y in (-2.0, -1.5, -1.0, -.5, 0, .5, 1.0, 1.5, 2.0) if not in_lane(5.26, y, 0, x=3.9)}
    wall = lambda y: y in free
    with K.at(M):
        for y in (-1.5, -.5, .5, 1.5):
            if not wall(y) or (clamped and abs(y) < 1):
                continue
            K.box((y, .34, .0), (.66, .44, .05), "dark", 0)
            for q in (-.17, 0, .17):
                K.box((y + q, .34, .045), (.05, .48, .13), "slate", 0)
            with K.on("slits"):
                K.box((y, .34, -.035), (.58, .36, .03), "forge", 0)
            C.tooth(K, (y, .66), (0, -1), .17, z=.02)
        for y in (-2.0, -1.0, 0, 1.0, 2.0):
            if wall(y) and not (clamped and not y):
                with K.at(T(y, 0, 0), SIDE.inverted()):         # buttress: x = out, y = across, z = up
                    K.loft([[(x0, -.13, z), (x0, .13, z), (x1, .13, z), (x1, -.13, z)][::-1] for x0, x1, z in ((-.05, .24, -.02), (-.05, .22, .20), (-.05, .10, .56), (-.05, .09, .74))], "iron")
                    K.box((.235, 0, .07), (.05, .16, .12), "gold", 0)
    for y in (-1.70, 1.70):                                    # seams of the rim
        if not in_lane(4.86, y, 0):
            K.box((4.86, y, 1.445), (.52, .05, .05), "dark", 0, rz(8 * (1 if y > 0 else -1)))


def ramp():
    """Broad iron ramp in front of the lane; its surface lies a finger's breadth under the game's floor."""
    X, z0 = LANE, 1.455
    slope = -degrees(atan2(z0 + .03, FOOT_Y - FRONT_Y))        # (the surface falls towards -y)
    K.loft([[(x, -FRONT_Y + .05, -.14), (x, -FRONT_Y + .05, z0), (x, -FRONT_Y - .01, z0), (x, -FOOT_Y, -.03), (x, -FOOT_Y - .05, -.14)] for x in (-X, X)], "iron")
    for s in (1, -1):                                          # landings beside the corners of the deck
        K.prism([(s * X, -2.74), (s * 1.98, -FRONT_Y + .02), (s * X, -FRONT_Y + .02)], -.14, 1.464, "iron", 0)
    with K.at(T(0, -FRONT_Y - .01, z0), rx(-slope)):           # local -y runs down the ramp
        L = sqrt((z0 + .03) ** 2 + (FOOT_Y - FRONT_Y) ** 2)
        for s in (1, -1):
            K.box((s * 2.52, -L / 2, -.02), (1.75, L - .22, .055), "slate", 0)
            K.sweep([(s * (X - .09), .02, 0), (s * (X - .09), -L + .04, 0)], [(-.07, -.05), (.07, -.05), (.07, .07), (.03, .11), (-.03, .11), (-.07, .07)], "gold")
            for i in range(6):
                K.box((s * 2.52, -.30 - i * .42, .01), (1.60, .10, .04), "dark", 0)
        K.box((0, -L / 2, -.02), (2.9, L - .16, .05), "dark", 0)
        with K.at(T(0, -.16, -.03), rz(-90)):
            A = [(0, -.42), (1.05, -.42), (.88, -1.10), (2.30, 0), (.88, 1.10), (1.05, .42), (0, .42)]
            K.prism(A, 0, .045, "gored", 0)
            K.sweep([(x, y, .03) for x, y in A], [(-.05, -.03), (.05, -.03), (.05, .018), (-.05, .018)], "gold", closed=True)
    for s in (1, -1):                                          # its cheeks: trim, slits, teeth
        with K.at(rz(90 * s - 90), T(X, 0, 0), SIDE):          # x = along the wall, y = up, z = out of it
            e = lambda y: -y * s * -1                          # world y -> local x
            for y, h in ((-4.10, 1.0), (-4.72, .85), (-5.34, .48)):
                x = y * s
                K.box((x, .10 + h / 2, .0), (.40, h * .62, .05), "dark", 0)
                K.box((x, .10 + h / 2, .04), (.05, h * .70, .08), "slate", 0)
                with K.on("slits"):
                    K.box((x, .10 + h / 2, -.03), (.33, h * .52, .03), "forge", 0)
            K.box((-5.1 * s, .05, .0), (2.5, .16, .10), "gold", 0)
            P = [(-2.9 * s, 1.36), (-4.47 * s, 1.36), (-6.50 * s, .0)]
            K.sweep([(x, y, 0) for x, y in P], [(-.05, -.03), (.05, -.03), (.05, .05), (-.05, .05)], "gold")


def spear4(p, L, mat="gold"):
    """Broad golden thorn on a dark foot."""
    with K.at(T(*p)):
        K.revolve([(.11, -.03, "dark"), (.095, .10, "dark"), (.065, .16, "dark"), (.092, .24, mat), (.066, L * .55, mat), (.004, L, mat)], mat, 5)


def track():
    """Two brass rails on a curved bed between the clamps, star points on its outer edge."""
    a0, a1 = 198.0, 299.0                                     # a little longer than the way of the clamps
    def arc(prof, mat):
        K.revolve(prof, mat, 26, arc=a1 - a0, start=a0)
    arc([(5.0, -.12, "dark"), (5.0, .20, "dark"), (5.45, .22, "slate"), (5.62, .20, "slate"), (5.64, .12, "dark"), (6.24, .10, "dark"), (6.24, -.12, "dark")], "slate")
    for r0, r1, h in ((6.16, 6.58, .34), (7.00, 7.36, .22)):     # two separate tracks, open ground between them
        arc([(r0 + .03, -.12), (r0 + .03, h * .5), (r1 - .03, h * .5), (r1 - .03, -.12)], "dark")
        for r, w in ((r0 + .065, .085), (r1 - .065, .085)):
            arc([(r - w, -.12), (r - w, h * .8), (r - w * .5, h), (r + w * .5, h), (r + w, h * .8), (r + w, -.12)], "gold")
        m = (r0 + r1) / 2
        arc([(m - .035, h * .3), (m - .035, h * .72), (m + .035, h * .72), (m + .035, h * .3)], "steel")
    arc([(5.74, .05), (5.74, .20), (5.80, .235), (5.90, .235), (5.96, .20), (5.96, .05)], "iron")
    n = 24
    for i in range(n):
        with K.at(rz(a0 + (a1 - a0) * (i + .5) / n)):
            K.box((6.37, 0, .19), (.30, .12, .07), "iron", 0)
            K.box((7.18, 0, .12), (.24, .12, .07), "iron", 0)
            if i % 3 == 1:
                K.box((6.79, 0, .02), (.46, .16, .16), "slate", .03)      # ties across the gap
                C.studs(K, [(5.85, 0, .235)], .055)
    for a in (215.8, 236.4, 256.9, 277.2):
        with K.at(rz(a), T(7.33, 0, .0)):
            K.prism([(-.05, -.25), (.03, -.29), (.42, 0), (.03, .29), (-.05, .25)], -.10, .17, "gold", .04)
            K.revolve([(.10, .16), (.10, .22), (.06, .26), (.004, .26)], "gold", 8)


def clamp(name, a, way, t0):
    """Clawed clamp that grips deck and rails: local x points outwards. At work it runs to and fro on the rails by `way` degrees."""
    u = UP_
    put(K, name, t0, t0 + .05, move=tuple(rz(a) @ Vector((2.0, 0, 1.4))))
    K.key("work", name, *[(s, dict(turn=way * q)) for s, q in ((0, 0), (.9, 1), (1.3, .86), (2.0, 1), (3.1, .1), (3.5, 0), (4.0, 0), (4.9, 1), (5.3, .86), (6.0, 1), (7.1, .1), (7.5, 0), (8, 0))])
    with K.on(name), K.at(rz(a)):
        S = [(4.75, .60 + u), (5.05, .55 + u), (5.30, -.10), (7.42, -.10), (7.55, .10), (7.42, .42), (6.65, 1.19), (6.20, 1.87), (5.55, 1.40 + u), (4.95, 1.32 + u), (4.62, 1.05 + u), (4.55, .80 + u)]
        with K.at(rx(90)):
            K.prism(S, -.28, .28, "iron", .05)
            for s in (1, -1):
                with K.at(scale(1, 1, s)):
                    K.prism([(5.42, .02), (6.5, .02), (6.35, 1.20), (5.95, 1.66), (5.42, 1.78)], .28, .37, "slate", .03)
                    for q in range(4):
                        K.box((5.62 + q * .2, .62, .375), (.09, .9, .05), "dark", 0)
                    K.sweep([(7.50, .0, .30), (7.40, .40, .30), (6.64, 1.17, .30), (6.18, 1.86, .30), (5.55, 1.38 + u, .30), (4.95, 1.30 + u, .30), (4.62, 1.03 + u, .30)], [(-.07, -.05), (.07, -.05), (.07, .06), (.0, .10), (-.07, .06)], "gold", up=(0, 0, 1))
                    C.studs(K, [(x, .12, .37) for x in (5.55, 6.35)], .05)
        for i in range(5):                                     # golden ribs over the neck
            x = 4.86 + i * .27
            K.box((x, 0, 1.36 + u + .06 * sin(i * .8)), (.15, .72, .15), "gold", .04)
            K.box((x + .135, 0, 1.35 + u), (.06, .56, .08), "dark", 0)
            for s in (1, -1):
                C.thorn(K, (x, s * .26, 1.40 + u), (.15, s * .35, 1), .46 if i % 2 else .62, .06, "gold", "dark")
        for x, z, m in ((6.52, 1.50, "gold"), (6.95, .97, "gold")):  # skulls on the sloping nose
            C.skull(K, (x, 0, z), .46, (.75, 0, .6), m, up=(-.4, 0, 1))
        for s in (1, -1):
            C.hook(K, (7.35, s * .24, .32), (1, s * .25, .22), .55, .10, (0, 0, .06), "gold")
            C.hook(K, (4.72, s * .24, .95 + u), (-1, s * .1, -.12), .50, .09, (0, 0, .08), "gold")


def tower():
    with K.at(T(1.36, -6.42, -.05), rz(17)):
        C.spire(K, 7.38, foot=(0, 1.55))
        for s in (1, -1):                                      # splayed foot
            K.loft([[(s * .28, -.95, .0), (s * .66, -.98, .0), (s * .66, .95, .0), (s * .28, .92, .0)], [(s * .28, -.90, .42), (s * .58, -.90, .42), (s * .58, .86, .42), (s * .28, .86, .42)], [(s * .20, -.6, .95), (s * .32, -.6, .95), (s * .32, .6, .95), (s * .20, .6, .95)]], "slate")
            K.box((s * .62, 0, .20), (.08, 1.6, .10), "gold", .025)
            C.studs(K, [(s * .63, y, .32) for y in (-.6, -.2, .2, .6)], .05, "steel", (s, 0, .2))


def spire_fire():
    """Panes inside the shaft of the spire (clip "study")."""
    with K.at(T(1.36, -6.42, -.05), rz(17)):
        for s, n in ((1, "a"), (-1, "b")):
            pane(K, "col" + n, (s * .125, .37, 3.32), (.03, .19, 2.15), (s * .078, 0, 0), clip="study", mat="rift", secs=6)
            pane(K, "fin" + n, (s * .065, -.17, 3.66), (.03, .30, 1.50), (s * .050, 0, 0), clip="study", mat="rift", secs=6, beat=1)
            with pieces(K, "grate" + n, .84, .88, out=.5, up=.3, dur=.04):
                for i in range(6):
                    K.box((s * .195, .37, 2.42 + i * .36), (.09, .24, .07), "iron", 0)
                for i in range(4):
                    K.box((s * .105, -.17, 3.12 + i * .36), (.09, .34, .07), "iron", 0)


def limbs():
    for name, x, y, pts, ax in (("tent_a", 4.31, 4.78, [(0, 0, -.1), (-.12, .04, .50), (-.02, .02, 1.00), (.22, -.16, 1.42), (.62, -.42, 1.52)], (1, .5, 0)),
                                ("tent_b", -6.10, -2.95, [(0, 0, -.1), (.12, -.05, .50), (-.04, .0, 1.00), (-.10, .06, 1.45), (.04, .0, 1.92)], (.4, 1, 0))):
        with K.at(T(x, y, 0)):
            K.tube([(0, 0, -.1), (0, 0, -.7), (0, 0, -1.29)], [.22, .13, .02], "rust", 7, 3)      # root in the ground, as deep as the old one
            K.revolve([(.56, -.10, "rust"), (.56, .04, "rust"), (.48, .17, "rust"), (.38, .20, "rust"), (.27, .08, "flesh"), (.05, -.04, "dark")], "rust", 5, start=12)
            for M in radial(9, 5):
                with K.at(M):
                    C.hook(K, (.40, 0, .15), (-.75, 0, .75), .26, .055, (0, 0, .03), "bone", 1)
            for M in radial(5, 48):
                with K.at(M):
                    K.box((.50, 0, .06), (.16, .24, .18), "rust", .04, rz(8))
            K.mover(name, (0, 0, .05), ax, sway=6, seconds=8)
            a = .83 if name == "tent_a" else .86
            grow(K, name, a, a + .07, new=False)
            with K.on(name):
                C.tentacle(K, pts, .24, "rust")


def poles():
    for k in range(8):
        a = radians(22.5 + 45 * k)
        q = Vector((5.02 * A8 * cos(a), 5.02 * A8 * sin(a), 1.40))
        if k in (5, 6):                                        # the lane
            continue
        with one(K):
            K.box((q.x, q.y, 1.44), (.30, .30, .18), "dark", .04, rz(22.5 + 45 * k))
            C.skull_pole(K, q, 1.52, .40, (-.45, -.85, .1), r=.058)


K.part("slits")                                                # the fire behind the slits of the plinth: one joint, it grows outwards through the wall
K.aside.add("slits")
K.key("work", "slits", *[(i, dict(size=(q, q, 1))) for i, q in enumerate((1.0175, 1.021, 1.0175, 1.021, 1.0175, 1.021, 1.0175, 1.021, 1.0175))])
with pieces(K, "plinth", 0, .18, lambda c: 0, sink=1.9, dur=.18):
    deck()
with pieces(K, "ramp", .16, .26, sink=1.8, dur=.10):
    ramp()
with K.at(BACK_LEFT):
    with pieces(K, "track", .22, .36, lambda c: 2 if c.length > 6.85 else 1 if c.length > 5.9 else 0, sink=1.9, dur=.06, order=lambda c, p: c):
        track()
    clamp("clamp0", 205.5, -5.5, .66); clamp("clamp1", 290.5, 5.5, .70)
    with pieces(K, "spire", .70, .86, lambda c: sum(c.z > z for z in (1.05, 4.72, 5.9)), out=.6, up=2.2, dur=.045, order=lambda c, p: c):
        tower()
    spire_fire()
leaves(); hub(); lift()
with pieces(K, "edge", .60, .72, sectors(8), out=.8, up=1.6, dur=.04):
    for k, M in enumerate(radial(8, 0)):
        with K.at(M):
            side(k)
with pieces(K, "roots", .78, .84, sectors(4), sink=1.9, dur=.05):
    limbs()
with pieces(K, "pole", .86, .93, sectors(8, start=22.5), out=.3, up=1.8, dur=.04):
    poles()
show_tally(K, count)
finish(K, tris=(2000, 27270))
