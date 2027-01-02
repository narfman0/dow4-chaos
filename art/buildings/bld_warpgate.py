"""Chaos warp gate: broken ring of ribbed iron on two stone towers, bone-jointed outer rail with nodes, black lances and crooked harpoons.
Clips: "build" (the towers rise out of their plinths, each half of the ring climbs out of the ground along its own circle and leaves course after course behind, then
rail, lances, fangs, chains), "study" and "work" (the warp: at rest it lies small and flat inside the left plinth; veins of light along the ring only in "work")."""
from common_chaos import *
import common_chaos as C
from staged import *

K = SKit("chaos", "bld_warpgate")
materials(K, .55, .9)
C.LOW = True
S = .55
K.mat("rose", (140, 121, 112), low=(98, 82, 75), high=(214, 198, 188), rough=.5, metal=.2, scale=1.0, extra=lambda n, l, c: nodes_mix(n, l, nodes_mix(n, l, c, (82, 66, 60), 2.2, .50, .62, .7, 12, .4, .8), (176, 158, 148), 1.7, .56, .68, .6, 12, .8, .8))
K.mat("rosedark", (96, 82, 76), low=(64, 54, 50), high=(180, 164, 154), rough=.55, metal=.2, scale=1.1)
K.mat("stone", (102, 100, 82), low=(62, 62, 52), high=(150, 146, 122), rough=.8, scale=1.2, bump=.6, extra=lambda n, l, c: nodes_mix(n, l, c, (70, 66, 56), 1.5, .5, .6, .8, 12, .6, .8))
K.mat("brass", (150, 116, 84), low=(100, 72, 52), high=(214, 180, 140), rough=.42, metal=.3, scale=1.2)
K.mat("joint", (128, 112, 84), low=(82, 68, 50), high=(188, 172, 138), rough=.6, scale=1.4)
K.mat("moss", (100, 100, 60), low=(64, 66, 42), high=(150, 148, 98), rough=.7, scale=1.4)
K.mat("pitch", (44, 40, 39), low=(30, 27, 27), high=(84, 78, 75), rough=.5, metal=.2, scale=1.2, dirt=.4)
fires(K, k=.9)
count = watch(K, globals())
wholes("skull chain thorn", globals(), vars(C))
CZ, R0, YC = 6.1, 8.47, .47


def P3(r, a, y=0.0):
    return Vector((r * cos(radians(a)), y, CZ + r * sin(radians(a))))


def arc(sec, a0, a1, n, mat):
    """Section of (radius offset, y) drawn along the ring from angle a0 to a1 (degrees, world xz plane)."""
    K.loft([[tuple(P3(R0 + r, a0 + (a1 - a0) * i / n, y)) for r, y in sec] for i in range(n + 1)], mat)


def rbox(r0, r1, y0, y1, c=.0):
    if c:
        return [(r0 + c, y0), (r1 - c, y0), (r1, y0 + c), (r1, y1 - c), (r1 - c, y1), (r0 + c, y1), (r0, y1 - c), (r0, y0 + c)]
    return [(r0, y0), (r1, y0), (r1, y1), (r0, y1)]


def on_ring(a, r=0.0):
    """Frame at ring angle a: x outwards along the radius, y along the ring (rising angle), z = world -y (towards the front)."""
    return T(0, 0, CZ) @ rx(90) @ rz(a) @ T(R0 + r, 0, 0)


BODY = [(-.74, -.48), (-.62, -.58), (-.42, -.58), (-.37, -.47), (.37, -.47), (.42, -.58), (.62, -.58), (.74, -.48), (.74, -.26), (.60, -.20), (.60, .20), (.74, .26)]
BODY += [(r, -y) for r, y in BODY[:8]][::-1] + [(-.74, .26), (-.60, .20), (-.60, -.20), (-.74, -.26)]
BIG = (115.0, 144.8, 165.8, 181.4, 207.0)
SMALL = (127.5, 156.6, 173.8, 194.0, 219.0, 233.0)


CUTS = (110.0, 127.5, 144.8, 156.6, 165.8, 181.4, 194.0, 207.0, 219.0, 233.0, 238.0)     # the courses of the ring meet under its hoops
T0, T1, PHI = .14, .66, 250.0                                  # the ring climbs between these shares of the construction, from this angle on


def course(k, side):
    """Joint of course k: all courses start as one at the foot, run up along the circle together, and each stays where it belongs."""
    a, name = (CUTS[k] + CUTS[k + 1]) / 2, f"ring{side}{k}"
    K.part(name, (0, 0, CZ))
    t0 = T0 + .03 * (side == "r")
    t = lambda q: (t0 + (T1 - T0) * (PHI - q) / (PHI - 118.0)) * BT
    sg = 1 if side == "l" else -1                             # (a mirrored half turns the other way)
    low = dict(move=(0, 0, -3.6), turn=sg * (PHI - a), axis=(0, -1, 0))
    keys = [(0, low), (t0 * BT, low)]
    if a < 236:
        keys.append((t(236), dict(turn=sg * (236 - a), axis=(0, -1, 0))))
    K.key("build", name, *keys, (t(min(a, 235.9)), dict(axis=(0, -1, 0))), ease=False)
    return K.on(name)


def ring(side):
    stops = sorted([110.0] + list(BIG) + list(SMALL) + [238.0])
    for k, (A, B) in enumerate(zip(CUTS, CUTS[1:])):
        mine = lambda a: A <= a < B
        with course(k, side):
            a0, a1 = max(110.5, A - .05), min(237.5, B + .31)
            arc(BODY, a0, a1, max(2, round((a1 - a0) / 4.0)), "rose")
            for r in ((.58, .70), (-.70, -.58)):              # pale riveted seam in the channel
                arc(rbox(r[0], r[1], -.115, .115), max(111, A - .05), min(237, B + .22), max(2, round((B - A) / 5)), "ash")
            for a, b in zip(stops, stops[1:]):
                if not mine((a + b) / 2):
                    continue
                a, b = a + 2.6, b - 2.6
                if b - a < 2:
                    continue
                for s in (1, -1):                             # sunk side plates, slats
                    y = (.44, .545) if s > 0 else (-.545, -.44)
                    arc(rbox(-.29, .29, *y), a, b, max(2, round((b - a) / 5)), "rose")
                    m = max(1, int((b - a) / 9))
                    for q in range(m):
                        with K.at(on_ring(a + (b - a) * (q + .5) / m)):    # joints between the slabs
                            K.box((0, 0, -s * .545), (.62, .045, .03), "pitch", 0)
                            C.studs(K, [(x, .12, -s * .545) for x in (-.18, .18)], .05, "ash", (0, 0, -s))
                for q in range(2):
                    with K.at(on_ring(a + (b - a) * (q + .5) / 2)):
                        C.studs(K, [(.75, 0, z) for z in (-.37, .37)], .07, "steel", (1, 0, 0))
            for a in filter(mine, SMALL):                     # double hoops
                for d in (-.75, .75):
                    arc(rbox(-.80, .80, -.65, .65, .10), a + d - .45, a + d + .45, 1, "rosedark")
                arc(rbox(-.77, .77, -.62, .62, .10), a - .5, a + .5, 1, "pitch")
                with K.at(on_ring(a)):
                    for s in (1, -1):
                        with K.at(scale(1, 1, s), T(0, 0, .64)):
                            K.revolve([(.16, -.05), (.16, .05), (.10, .11), (.004, .11)], "brass", 8)
            for a in filter(mine, BIG):
                clamp(a)
            if k == len(CUTS) - 2:                            # cut face of the foot
                with K.at(on_ring(237.6)):
                    K.box((0, 0, 0), (1.36, .16, 1.06), "rosedark", .05)
                    for x in (-.4, 0, .4):
                        K.box((x, .09, 0), (.22, .05, .7), "pitch", 0)
            if k == 0:                                        # broken upper end with the horn cap
                with K.at(on_ring(110.2)):
                    K.loft([[(x * q, -d, y * q) for x, y in ((-.50, -.40), (.44, -.46), (.52, .02), (.44, .44), (-.46, .42), (-.55, -.02))] for d, q in ((-.2, .95), (.30, .92), (.66, .74), (.82, .50))], "moss")
                    for q in (.18, .50):
                        K.box((0, -q + .06, 0), (1.02 - q * .3, .07, .86 - q * .3), "brass", .02)
                    K.tube([(0, -.85, 0), (.05, -1.6, 0), (.0, -2.5, 0)], [.10, .065, .012], "ash", 6, 5)
    for i, a in enumerate(BIG[::-1]):                         # fangs on the inner side of the brackets, after the ring stands
        t = .74 + .03 * i
        with K.at(on_ring(a)), grow(K, f"fang{side}{i}", t, t + .05, (-.86, 0, 0)):
            for s in (1, -1):
                for y in (-.32, .32):
                    C.thorn(K, (-.88, y * .8, s * .42), (-1, .0, s * .16), .62, .095, "steel", "rosedark", 6)
            C.thorn(K, (-.90, 0, 0), (-1, -.28, 0), 1.15, .15, "steel", "rosedark", 6)
    for f, s in (("f", -1), ("b", 1)):                        # veins of light in the side plates
        K.part(f"vein{side}{f}", (0, 0, CZ)); K.aside.add(f"vein{side}{f}")
        u = s * .068
        K.key("work", f"vein{side}{f}", *[(WORK * i / 6, dict(move=(0, u + s * .012 * (i % 2), 0))) for i in range(7)])
        with K.on(f"vein{side}{f}"):
            for a, b in zip(stops, stops[1:]):
                if b - a > 8:
                    arc(rbox(-.13, .13, *sorted((s * .495, s * .525))), a + 3.0, b - 3.0, max(1, round((b - a - 6) / 6)), "rift")


def clamp(a):
    """Broad bracket: raised frame round a quilted field on both cheeks."""
    w = 3.1
    arc(rbox(-.90, .90, -.73, .73, .12), a - w, a + w, 2, "rose")
    for d in (-w, w):
        arc(rbox(-.97, .97, -.80, .80, .12), a + d - .55, a + d + .55, 1, "rose")
    with K.at(on_ring(a)):
        for s in (1, -1):
            with K.at(scale(1, 1, s), T(0, 0, .73)):
                K.box((0, 0, .0), (1.36, .68, .06), "rosedark", 0)
                for i in range(4):
                    for j in range(2):
                        with K.at(T(-.48 + i * .32, -.155 + j * .31, .025)):
                            K.revolve([(.215, 0), (.004, .055)], "rose", 4, start=0)
                C.studs(K, [(x, y, .08) for x in (-.84, .84) for y in (-.45, .45)], .075)
        K.box((.93, 0, 0), (.10, .62, .74), "brass", .03)
        K.box((.98, 0, 0), (.08, .36, .42), "pitch", .02)


RAIL = [(-9.88, .47, 6.3), (-9.80, .47, 8.3), (-9.75, .47, 10.05), (-9.30, .47, 11.35), (-8.42, .47, 12.41), (-7.45, .47, 13.45), (-6.33, .47, 14.28), (-5.15, .47, 14.95), (-3.89, .47, 15.40), (-2.24, .47, 15.72), (-1.36, .47, 15.76)]


def rail(side):
    """Jointed rail like a chain of long bones, nodes with lances, harpoon on the skull box. x is counted from the middle of the gate."""
    V = [Vector((x, 0, z)) for x, _y, z in RAIL]
    m = 60
    pts, rs = [], []
    for i in range(m + 1):
        pts.append(spline(V, i / m)); rs.append(.20 if i % 6 == 0 else (.165 if i % 6 in (1, 5) else .125))
    t0 = .66 + .02 * (side == "r")
    for k in range(5):                                        # five bones, each growing out of the end of the last
        i0, i1 = k * 12, k * 12 + 12
        with grow(K, f"rail{side}{k}", t0 + .028 * k, t0 + .028 * k + .045, pts[i0]):
            K.tube(pts[i0:i1 + 1], [x + .001 * k for x in rs[i0:i1 + 1]], "joint", 7, 12)
    def node(p, s, rot, mat="brass"):
        with K.at(T(*p), ry(rot)):
            K.box((0, 0, 0), (s, s * 1.05, s), mat, .07)
            for f in (0, 90, 180, 270):
                with K.at(ry(f), T(0, 0, s / 2)):
                    K.revolve([(s * .30, -.02), (s * .30, .05), (s * .2, .07), (s * .19, .03, "pitch"), (.004, .03, "pitch")], mat, 6)
            for s2 in (1, -1):
                C.studs(K, [(x * s * .33, s2 * s * .525, z * s * .33) for x in (-1, 1) for z in (-1, 1)], s * .09, "steel", (0, s2, 0))
                K.box((0, s2 * s * .53, 0), (s * .34, .05, s * .34), "rosedark", 0)
    for (x, z), tip, foot, rot in (((-8.42, 12.41), (-10.90, 14.44), (-7.1, 11.33), 38), ((-3.89, 15.40), (-4.41, 17.02), (-3.40, 14.05), 14), ((-2.24, 15.72), (-1.35, 17.80), (-3.02, 13.98), 20)):
        n = f"lance{side}{abs(x):.0f}"
        t = .74 + .006 * (12 - abs(x)) + .02 * (side == "r")
        with grow(K, n, t, t + .05, (x, 0, z)):
            node((x, 0, z), .50, rot)
            K.tube([(x, 0, z), tuple(Vector((x, 0, z)).lerp(Vector((tip[0], 0, tip[1])), .5) + Vector((.03, 0, .02))), (tip[0], 0, tip[1])], [.115, .075, .012], "pitch", 6, 5)
            K.tube([(foot[0], 0, foot[1]), (x, 0, z)], [.13, .10], "pitch", 6)
    with grow(K, f"lance{side}6", .80, .85, (-6.33, 0, 14.28)):
        node((-6.33, 0, 14.28), .46, 32)
        K.tube([(-6.33, 0, 14.28), (-7.3, .04, 15.6), (-8.10, 0, 17.06)], [.10, .075, .012], "joint", 6, 6)
        K.tube([(-5.15, 0, 12.95), (-5.75, .03, 13.65), (-6.33, 0, 14.28)], [.12, .095, .10], "joint", 6, 4)
    # box with the skull, harpoon, two stays
    with grow(K, f"box{side}", .72, .78, (-9.75, 0, 9.7)):
        with K.at(T(-9.75, 0, 10.05)):
            K.box((0, 0, 0), (.98, .98, .86), "rose", .09)
            for s in (1, -1):
                with K.at(scale(1, s, 1), T(0, -.49, 0), FRONT):
                    K.box((0, 0, 0), (.62, .56, .08), "rosedark", .02)
                    C.skull(K, (0, .02, .08), .46, (0, 0, 1), "brass", up=(0, 1, 0))
                    C.studs(K, [(x, y, .0) for x in (-.38, .38) for y in (-.32, .32)], .07)
            K.box((0, 0, .46), (.6, .6, .10), "rosedark", .03)
            K.box((-.52, 0, 0), (.10, .5, .5), "rosedark", .02)
        K.tube([(-10.25, 0, 10.10), (-11.3, 0, 10.20), (-12.36, 0, 10.26), (-13.05, 0, 10.85), (-13.45, 0, 11.15)], [.10, .085, .09, .06, .05], "joint", 6, 12)
        with K.at(aim((-13.10, 0, 10.88), (-13.80, 0, 11.42))):
            K.revolve([(.05, 0), (.20, .12), (.10, .42), (.004, .84)], "ash", 4, sy=.4)
        for (x0, z0), (x1, z1) in (((-9.30, 10.0), (-8.55, 9.72)), ((-9.78, 8.38), (-8.95, 8.36))):
            K.tube([(x0, 0, z0), (x1, 0, z1)], .11, "brass", 6)
            K.box((x1 - .02, 0, z1), (.14, .5, .5), "brass", .03)
    for k, (p, q_, sag) in enumerate((((-9.30, -.34, 11.0), (-7.75, -.50, 10.55), .75), ((-6.33, -.20, 14.1), (-5.0, -.50, 13.25), .55))):
        with grow(K, f"chain{side}{k}", .88 + .03 * k, .93 + .03 * k, p):
            C.festoon(K, p, q_, sag, .42, mat="pitch")


def plinth():
    """Stone plinth with iron rim on a footing of rough blocks that reaches the ground."""
    with K.at(T(-9.80, .0, 0)):                              # middle of the tower
        W, D = 2.12, 1.82
        O = lambda e: [(-W - e, -D + .55), (-W + .55, -D - e), (W - .55, -D - e), (W + e, -D + .55), (W + e, D - .55), (W - .55, D + e), (-W + .55, D + e), (-W - e, D - .55)]
        K.plate([Vector(p) for p in O(.34)], [(.0, -1.67, "stone"), (.03, -1.22, "stone"), (.14, -1.16, "stone"), (.16, -1.12, "stone"), (.22, -.74, "stone"), (.42, -.70, "stone")], .06, 1)
        K.plate([Vector(p) for p in O(.10)], [(.0, -.75, "rosedark"), (0, -.45, "rosedark"), (.12, -.38, "rosedark"), (.14, -.40, "stone"), (.20, .55, "stone"), (.18, .57, "rose"), (.02, .66, "rose"), (.0, .92, "rose"), (.10, 1.06, "rose"), (.36, 1.10, "rose"), (.42, 1.02, "rosedark"), (1.0, 1.42, "rosedark")], .06, 1)
        for sx, sy, L in ((0, -1, W), (0, 1, W), (1, 0, D), (-1, 0, D)):
            o = Vector((sx, sy, 0))
            u = Vector((-sy, sx, 0))
            e = (D if sy else W) + .08
            for q in (-1.05, -.35, .35, 1.05) if sy else (-.75, 0, .75):
                C.thorn(K, o * e + u * q + Vector((0, 0, .80)), o + Vector((0, 0, .10)), .46, .085, "steel", "rosedark", 6)
            w = 1.36 if sy else 1.06                          # rough-hewn rock between the claws
            with K.at(T(*(o * (e - .17))), rz(degrees(atan2(o.y, o.x))), SIDE):
                G = [[(-w + 2 * w * i / 12, -.42 + .98 * j / 5, .0 if i in (0, 12) or j in (0, 5) else .07 + .13 * noise.noise(Vector((i * .83 + 9 * sx, j * 1.1 + 5 * sy, 3)))) for i in range(13)] for j in range(6)]
                V = [p for r in G for p in r] + [(p[0], p[1], -.1) for r in G for p in r]
                F = [(j * 13 + i, j * 13 + i + 1, (j + 1) * 13 + i + 1, (j + 1) * 13 + i) for j in range(5) for i in range(12)]
                B = [(i, 0) for i in range(13)] + [(12, j) for j in range(1, 6)] + [(i, 5) for i in range(11, -1, -1)] + [(0, j) for j in range(4, 0, -1)]
                ix = [j * 13 + i for i, j in B]
                F += [(ix[k], ix[k - 1], ix[k - 1] + 78, ix[k] + 78) for k in range(len(ix))] + [tuple(q + 78 for q in ix[::-1])]
                K.emit(V, F, "stone", smooth=False)


def claws():
    """Claws over the corners."""
    with K.at(T(-9.80, .0, 0)):                              # middle of the tower
        W, D = 2.12, 1.82
        O = lambda e: [(-W - e, -D + .55), (-W + .55, -D - e), (W - .55, -D - e), (W + e, -D + .55), (W + e, D - .55), (W - .55, D + e), (-W + .55, D + e), (-W - e, D - .55)]
        for sx in (1, -1):                                   # claws over the corners
            for sy in (1, -1):
                with K.at(scale(sx, sy, 1), T(W - .35, D - .35, 0), rz(41)):
                    with K.at(rx(90)):
                        K.prism([(-.55, 1.25), (-.45, 1.52), (.10, 1.55), (.42, 1.25), (.62, .50), (.78, -.45), (.78, -.75), (.30, -.75), (.18, .55), (-.10, 1.12)], -.27, .27, "rose", .05)
                    K.box((.10, 0, 1.55), (.40, .30, .08), "rosedark", .02)
                    with K.at(T(.52, 0, .86), ry(72)):
                        K.revolve([(.17, 0), (.17, .07), (.10, .12), (.004, .12)], "brass", 8)
                    K.box((.70, 0, .05), (.10, .30, .8), "rosedark", .02, ry(-9))
                    C.thorn(K, (-.05, 0, 1.55), (.3, 0, 1), .52, .09, "steel", "rosedark", 6)


def shaft():
    """Winged shaft."""
    with K.at(T(-9.80, .0, 0)):                              # middle of the tower
        W, D = 2.12, 1.82
        O = lambda e: [(-W - e, -D + .55), (-W + .55, -D - e), (W - .55, -D - e), (W + e, -D + .55), (W + e, D - .55), (W - .55, D + e), (-W + .55, D + e), (-W - e, D - .55)]
        # shaft
        K.revolve([(1.18, 1.30, "rosedark"), (1.18, 1.62, "rosedark"), (1.05, 1.72, "rosedark"), (1.0, 1.80, "stone"), (.93, 3.75, "stone"), (1.0, 3.80, "rose"), (1.10, 3.90, "rose"), (1.10, 4.20, "rose"), (1.0, 4.34, "rose"), (.70, 4.42, "rose")], "stone", 8, start=22.5)
        for M in radial(8, 0):
            with K.at(M):
                K.box((.90, .36, 2.75), (.12, .13, 1.9), "rosedark", .03)
        for M in radial(8, 22.5):
            with K.at(M):
                C.thorn(K, (1.08, 0, 4.18), (.9, 0, .7), .40, .075, "steel", "rosedark", 5)
        for M, o in ((radial(4, 0)[0], 1.55), (radial(4, 0)[1], 1.75), (radial(4, 0)[2], 1.55), (radial(4, 0)[3], 1.75)):   # stepped wings
            with K.at(M, rx(90)):
                K.prism([(.6, 1.2), (o, 1.2), (o, 2.05), (1.02, 3.62), (.6, 3.62)], -.20, .20, "stone", .04)
                K.sweep([(o + .02, 1.3, 0), (o + .02, 2.08, 0), (1.05, 3.68, 0), (.85, 3.78, 0)], [(-.24, -.06), (.24, -.06), (.24, .05), (.18, .09), (-.18, .09), (-.24, .05)], "rose", up=(1, .35, 0))
                for q in range(3):
                    p = Vector((o, 2.08, 0)).lerp(Vector((1.05, 3.68, 0)), .18 + q * .32)
                    for s in (1, -1):
                        C.studs(K, [(p.x + .05, p.y + .02, s * .13)], .07, "brass", (1, .4, 0))
                C.thorn(K, (o * .98, 2.12, 0), (1, .5, 0), .42, .08, "steel", "rosedark", 5)


def arm():
    """Neck and the arm that carries the ring."""
    with K.at(T(-9.80, .0, 0)):                              # middle of the tower
        W, D = 2.12, 1.82
        O = lambda e: [(-W - e, -D + .55), (-W + .55, -D - e), (W - .55, -D - e), (W + e, -D + .55), (W + e, D - .55), (W - .55, D + e), (-W + .55, D + e), (-W - e, D - .55)]
        # neck
        K.revolve([(.62, 4.35), (.62, 4.55), (.70, 4.60), (.70, 4.72), (.58, 4.76), (.58, 4.92), (.70, 4.96), (.70, 5.08), (.58, 5.12), (.58, 5.30), (.72, 5.36), (.72, 5.60)], "rosedark", 10)
        for M in radial(6, 0):
            with K.at(M):
                C.thorn(K, (.68, 0, 5.02), (1, 0, -.35), .38, .07, "steel", "rosedark", 5)
        # arm to the ring
        with K.at(rx(90)):
            K.prism([(-.80, 5.48), (-.98, 5.70), (-.98, 6.12), (-.70, 6.42), (1.30, 6.42), (1.30, 5.48)], -.74, .74, "rose", .10)
            K.prism([(-.62, 5.62), (-.80, 5.78), (-.80, 6.06), (-.58, 6.27), (1.0, 6.27), (1.0, 5.62)], -.80, .80, "rosedark", .03)
            for s in (1, -1):
                for x in (-.35, .10, .55):
                    with K.at(T(x, 5.95, s * .80), rx(0 if s > 0 else 180)):
                        K.revolve([(.17, -.01), (.17, .05), (.11, .09), (.004, .09)], "brass", 7)
        K.box((.0, 0, 6.44), (.86, .86, .16), "rosedark", .04)
        for sy in (1, -1):
            for x in (-.6, .1):
                C.thorn(K, (x, sy * .72, 5.60), (0, sy, -.5), .44, .08, "steel", "rosedark", 5)
        C.thorn(K, (-.95, 0, 5.80), (-1, 0, -.1), .42, .085, "steel", "rosedark", 5)


WARP = Vector((-9.80, 0, .08))                                 # where the warp lies at rest: flat in the left plinth, which is solid round it
STUDY, WORK, R = 14.0, 6.0, 1.36


def warp():
    """The swirl between the halves: a ragged lens with two layers of curved arms that turn at different speeds. "warp" carries it up, stands it upright and sizes it."""
    c = WARP
    K.part("warp", c); K.aside.add("warp")
    up = Vector((0, 0, CZ)) - c
    for clip, secs, size in (("study", STUDY, 3.35), ("work", WORK, 4.15)):
        K.key(clip, "warp", *[(secs * i / 4, dict(move=up, turn=90, axis=(1, 0, 0), size=size * (1 - .05 * (i % 2)))) for i in range(5)])
    for name, turns in (("whirl", 1), ("heart", 2)):
        K.part(name, c); K.under(name, "warp"); K.aside.add(name)
        K.key("study", name, (0, {}), (STUDY, dict(turn=360)), ease=False)
        K.key("work", name, (0, {}), (WORK, dict(turn=360 * turns)), ease=False)
    rnd, n = random.Random(4), 24
    lens = lambda r: .15 * (1 - (r / R) ** 2) + .012               # half its thickness at radius r
    E = [1 + (.07 if i % 2 else -.06) + rnd.uniform(-.05, .05) for i in range(n)]
    ring_ = lambda r, z, k=1.0: [(c.x + r * (1 + (E[i] - 1) * k) * cos(2 * pi * i / n), c.y + r * (1 + (E[i] - 1) * k) * sin(2 * pi * i / n), c.z + z) for i in range(n)]
    with K.on("whirl"):
        K.loft([ring_(.10, -lens(0), 0), ring_(.34 * R, -lens(.34 * R), .5), ring_(.50 * R, -.02, 2.2), ring_(.50 * R, .02, 2.2), ring_(.34 * R, lens(.34 * R), .5), ring_(.10, lens(0), 0)], "rift")

    def arms(m, r0, r1, sweep, w, mat, z, start):
        for k in range(m):
            for s in (1, -1):
                A, B = [], []
                for i in range(8):
                    t = i / 7
                    r = r0 + (r1 - r0) * t * (1 + .05 * rnd.uniform(-1, 1))
                    a = radians(start + 360 * k / m + sweep * t ** .8)
                    q = w * sin(pi * min(1, .12 + t * .88)) ** .7 * (1 - .35 * t) + .004
                    h = s * (lens(min(r, R)) + z)
                    d = Vector((-sin(a), cos(a)))
                    p = Vector((c.x + r * cos(a), c.y + r * sin(a)))
                    A.append([(p.x - d.x * q, p.y - d.y * q, c.z + h * .4), (p.x - d.x * q * .5, p.y - d.y * q * .5, c.z + h), (p.x + d.x * q * .4, p.y + d.y * q * .4, c.z + h), (p.x + d.x * q, p.y + d.y * q, c.z + h * .4)])
                K.loft(A, mat)
    with K.on("whirl"):
        arms(5, .24 * R, 1.06 * R, 175, .185, "rift", -.02, 0)          # broad arms with the night between them, a bright wisp on each
        arms(5, .30 * R, 1.13 * R, 170, .050, "forge", .035, -14)
    with K.on("heart"):
        arms(3, .05 * R, .60 * R, 210, .075, "glow", .045, 20)
        K.ball(tuple(c), (.17 * R, .17 * R, .205), "glow", 12, 6)


for side, M in (("l", Matrix()), ("r", MIRROR_X)):
    with K.at(T(-.11, YC, 0), M):
        d = .02 * (side == "r")
        for name, f, a, b, deep in (("plinth", plinth, .0, .13, 3.4), ("claws", claws, .10, .19, 4.2), ("shaft", shaft, .15, .27, 6.6), ("arm", arm, .25, .38, 8.8)):
            with pieces(K, name + side, a + d, b + d, sink=deep, dur=b - a):
                f()
        ring(side); rail(side)
with K.at(T(-.11, YC, 0)):
    warp()
show_tally(K, count)
finish(K, tris=(2000, 38200))
