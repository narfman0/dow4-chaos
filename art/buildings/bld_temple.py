"""Chaos temple, the infantry barracks: round summoning pad with the split star door in front (-y), behind it the blade spire and the armoured hall under trophy yokes,
three daemon limbs.

Scale in the game 1.88; the ground is z = G, the lowest point of the model. Units come up in the pit under the star door and walk out along -y.
"door": the two jaws (a half of the pad's floor and the rim before and behind it, with post and arrow) tip up and outwards on hinges at the left and right edge; below them lie the pit, the warp
rift and a ramp to the outside. "work": the leaves (children of the jaws) breathe open, seams and arrows glow. "make": the eight great arrows round the pad light up
one after the other. "study": suns and porches of the hall and the bowl on its roof pulse."""
from common_chaos import *
import common_chaos as C
from contextlib import nullcontext
from staged import *

G, FL = -.14, .05                                            # ground; floor of the pit: 0.19 units (0.36 m) above it, as the game's own
K = SKit("chaos", "bld_temple", box=((-4.1, -6.1, G), (4.1, 6.5, 7.73)))
C.LOW = True
materials(K, 1.2, .80)
fires(K)
count = watch(K, globals())
wholes("skull chain festoon horror sinews spear skull_pole flayed star8 eye_star arrow thorn", globals(), vars(C))
W = T(.13, .34, 0) @ rz(180)                                 # hall and spire as they were built, turned round: their front looks at the pad from behind
HX, HY, HL = -.39, -4.30, 3.29                              # hall: middle and half length, before the turn
MX, MY = .52, 4.64                                           # its middle after it
OUT = [(-1.76, -.12), (-1.72, 1.06), (-.58, 2.88), (.58, 2.88), (1.72, 1.06), (1.76, -.12)]
INN = [(-1.40, -.12), (-1.40, .96), (-.40, 2.52), (.40, 2.52), (1.40, .96), (1.40, -.12)]


def pulse(name, c, up, secs=5.0):
    """Lies hidden at c, comes out by `up` and sinks back, once a loop, while the building studies."""
    K.part(name, c)
    K.key("study", name, (0, {}), (secs * .4, dict(move=up)), (secs * .6, dict(move=up)), (secs, {}))
    K.aside.add(name)


def hall():
    prof = [(-1.45, -.12), (1.45, -.12), (1.45, 1.36), (.54, 2.76), (-.54, 2.76), (-1.45, 1.36)]
    with K.at(W, T(HX, HY, 0)):
        with pieces(K, "core", .10, .21, sink=3.2, dur=.11):
            K.loft([[(x, y, z) for y, z in prof] for x in (-2.62, 2.62)], "iron")
        with pieces(K, "end", .22, .43, lambda c: (sum(c.z > z for z in (1.45, 2.6)), c.x > MX), out=1.5, up=1.0, mid=(MX, MY)):
            for s, side in ((1, "a"), (-1, "b")):
                with K.at(scale(s, 1, 1)):
                    end(side)
        with pieces(K, "flank", .32, .53, lambda c: (c.z > 1.36, c.x > MX + .46, c.y > MY), out=1.3, up=1.2, mid=(MX, MY)):
            for s in (1, -1):
                with K.at(scale(1, s, 1)):
                    flank(s)
        with pieces(K, "ridge", .50, .64, lambda c: (c.z > 2.95, int((c.x + 3) // 1.6)), out=0, up=1.8, order=lambda c, p: (c[0], p.x)):
            ridge()


def end(side):
    """One gable end (looks along +x): thick frame, porch, door with the star, yoke with trophies."""
    with K.at(T(HL, 0, 0), rz(90)):                          # local: x = world y, -y = outwards
        frame_arch(K, OUT, INN, 0, .74, "iron", .05)
        for y, w in ((-.005, .11), (.70, .10)):              # gold on both edges of the frame
            for a, b in zip(OUT, OUT[1:]):
                o = Vector((b[1] - a[1], 0, a[0] - b[0])).normalized() * -1
                A, B = Vector((a[0], y, a[1])), Vector((b[0], y, b[1]))
                with K.at(aim(A, B, o)):
                    L = (B - A).length
                    K.box((0, .0, L / 2), (.13, .13, L + .05), "gold", .035)
        for a, b in zip(INN, INN[1:]):
            A, B = Vector((a[0], -.01, a[1])), Vector((b[0], -.01, b[1]))
            K.tube([A, B], .04, "gold", 6)
        mids = [((a[0] + b[0]) / 2, .06, (a[1] + b[1]) / 2) for a, b in zip(OUT, INN)]
        pulse(f"porch{side}", (0, .06, 1.3), (0, -.085, 0))
        with K.on(f"porch{side}"):
            K.sweep(mids, [(-.07, -.03), (.07, -.03), (.07, .03), (-.07, .03)], "forge", up=(0, -1, 0))
        # jogged shoulder plates on the slopes
        for s in (1, -1):
            M, w0, w1, H = quad((s * 1.72, .72, 1.06), (s * 1.72, .02, 1.06), (s * .58, .72, 2.88), (s * .58, .02, 2.88)) if s > 0 else quad((s * 1.72, .02, 1.06), (s * 1.72, .72, 1.06), (s * .58, .02, 2.88), (s * .58, .72, 2.88))
            e = -s                                             # local x that points inwards (+y of this frame)
            with K.at(M):
                K.prism([(e * .30, H * .52), (e * .52, H * .62), (e * .52, H + .02), (e * .30, H + .02)], -.12, .05, "iron", .03)
                trim(K, [(e * .37, -.02), (e * .37, H * .50), (e * .58, H * .61), (e * .58, H + .04)], .11, .10, closed=False)
                for i, y in enumerate((.22, .78, 1.30, 1.82)):
                    skull(K, (-e * .04, y, .06), .20, (0, 0, 1), "gold" if i % 2 else "bone", up=(0, 1, 0))
                for y in (.44, .56):                          # black clamps
                    K.box((e * .20, y, .04), (.44, .07, .16), "dark", .02)
                tooth(K, (e * .53, H * .80), (e, 0), .24)
                tooth(K, (e * .36, H * .36), (e, 0), .20)
            # leg: tongued skull
            skull(K, (s * 1.80, .36, .84), .34, (s, 0, 0))
            K.tube([(s * 1.90, .36, .70), (s * 1.93, .38, .50), (s * 1.86, .35, .28)], [.055, .05, .01], "flesh", 6, 5, flat=1.6)
            with K.at(T(s * 1.75, .36, -.08), rz(90 * s), rx(90)):
                tooth(K, (0, 0), (0, 1), .22)
            K.box((s * 1.60, .36, .0), (.46, .80, .22), "dark", .05)
        # porch and door
        with K.at(T(0, .52, 0), FRONT):
            panel(K, [(-1.36, -.06), (1.36, -.06), (1.36, .94), (.39, 2.46), (-.39, 2.46), (-1.36, .94)], .09, .09, teeth=(1, 5), under=.2)
            zig = [(.02, 2.40), (-.05, 2.12), (.09, 1.98), (-.06, 1.80), (.06, 1.62), (0, 1.48)]
            for q in (zig, [(x, .50 - (z - 1.48) * .56) for x, z in zig]):
                trim(K, q, .07, .07, closed=False, z=.02)
            with K.at(T(0, .97, .02)):
                K.revolve([(.44, .0, "bone"), (.44, .10, "bone"), (.40, .14, "bone"), (.35, .14, "bone"), (.32, .08, "dark"), (.01, .08, "dark")], "bone", 20)
                pulse(f"sun{side}", (0, 0, .04), (0, 0, .035))
                with K.on(f"sun{side}"):
                    K.revolve([(.31, .025), (.31, .052), (.01, .052)], "glow", 16)
                with K.at(T(0, 0, .07)):
                    star8(K, .33, "bone", .06, hub="red", ring=False, w=.13)
            for s in (1, -1):
                festoon(K, (s * 1.24, .92, .06), (s * .42, .98, .10), .16, .16, 2, .19, (0, 0, 1), (0, -1, 0))
                tooth(K, (s * .30, 1.98), (s, .2), .16, z=.02)
                tooth(K, (s * .30, .52), (s, -.2), .16, z=.02)
                K.box((s * .75, .10, .03), (1.0, .06, .05), "iron", .01)
        # yoke: two horned arms with thorns, a skull at each end, cable below
        skull(K, (0, -.03, 2.68), .26, (0, -1, 0))
        K.box((0, .36, 2.92), (1.1, .34, .14), "iron", .04)
        for s in (1, -1):
            P = [(s * .40, .36, 2.94), (s * .85, .36, 2.86), (s * 1.25, .36, 2.92), (s * 1.62, .36, 3.10)]
            K.tube(P, [.12, .11, .09, .055], "dark", 8, 12, flat=1.1)
            for i in range(4):
                q = spline(P, .10 + i * .29)
                spear(K, (q.x, q.y, q.z + .04), .34 + .04 * i, "gold", "rust", .022, .2)
            for q in (.25, .5, .75):
                c = spline(P, q)
                K.ring(tuple(c), .105 - .03 * q, .025, "iron", (s, 0, .2), 8, 4)
            skull(K, (s * 1.60, .36, 2.92), .32, (s * .7, -.6, -.1))
            K.cable((s * .62, .36, 2.82), (s * 1.52, .36, 2.86), .20, .035, "dark", 6, 7)
        for x in (-.3, 0, .3):
            spear(K, (x, .36, 2.98), .30, "gold", "rust", .022, .2)


def flank(s):
    """Long side looking along -y; s = -1 looks at the pad (more of everything), 1 is the back of the building."""
    XL, XM, XR = -2.62, -.43, 2.62
    # left half: war-scarred slope, sill, plain wall, plinth
    M, w0, w1, H = quad((XL, -1.47, 1.36), (XM, -1.47, 1.36), (XL, -.55, 2.77), (XM, -.55, 2.77))
    with K.at(M):
        panel(K, [(-w0 + .02, .05), (w0 - .06, .05), (w0 - .06, H - .03), (-w0 + .02, H - .03)], .07, .06, "gore", "iron", r=.03)
        with K.at(T(.10, H * .60, .0)):
            horror(K, .92, "corpse", 11, 860 if s < 0 else 460)
        with K.at(T(-.58, H * .36, .0), rz(12)):
            horror(K, .58, "corpse", 12, 560 if s < 0 else 300)
        if s < 0:
            with K.at(T(.74, H * .24, .0), rz(-30)):
                horror(K, .46, "corpse", 13, 450)
        with K.at(T(0, H * .5, .03)):
            sinews(K, 1.7, 1.2, 8 if s < 0 else 3, .035, seed=5)
        with K.at(T(-w0 + .06, H * .36, .05), rz(38)):
            arrow(K, .62, .34, h=.06)
    K.box(((XL + XM) / 2, -1.46, 1.32), (XM - XL, .20, .12), "iron", .03)
    K.box(((XL + XM) / 2, -1.45, .95), (XM - XL - .16, .06, .52), "hide", .02)
    for i in range(3):
        K.box((XL + .30 + i * .72, -1.47, .95), (.10, .12, .56), "iron", .02)
    K.box(((XL + XM) / 2, -1.50, .28), (XM - XL, .30, .66), "iron", .05)
    for i in range(3):
        K.box((XL + .22 + i * .08, -1.66, .46), (.045, .03, .12), "dark", 0)
    K.box(((XL + XM) / 2, -1.56, -.03), (XM - XL, .26, .14), "gold", .03)
    with K.at(T(0, -1.645, .02), FRONT):
        for i in range(4):
            tooth(K, (XL + .30 + i * .52, 0), (0, 1), .19)
    # right half: gold-framed slope that leaves room for the shrine, wall, machine casing
    M, w0, w1, H = quad((XM, -1.55, 1.30), (XR, -1.55, 1.30), (XM, -.60, 2.80), (XR, -.60, 2.80))
    with K.at(M):
        K.prism([(-w0, -.02), (w0, -.02), (w0, H), (-w0, H)], -.12, .02, "gore", .02)
        N = [(-w0 + .06, .06), (w0 - .02, .06), (w0 - .02, H - .06), (.16, H - .06), (-.06, H - .32), (-.86, H - .32), (-1.08, H - .06), (-w0 + .02, H - .06), (-w0 + .02, H * .60), (-w0 + .14, H * .50)]
        trim(K, N, .14, .10)
        for x in (-1.05, -.35, .35, 1.0):
            tooth(K, (x, .12), (0, 1), .26 if x != -.35 else .32)
        for x, y in ((-.46, H - .38), (.30, H - .12), (1.05, H - .12)):
            tooth(K, (x, y), (0, -1), .24)
        for y in (.45, .85, 1.25):
            tooth(K, (w0 - .08, y), (-1, 0), .18)
        with K.at(T(-.40, H * .40, .02)):
            horror(K, .80, "corpse", 21, 780 if s < 0 else 420)
        with K.at(T(-1.02, H * .50, .02), rz(10)):
            horror(K, .48, "corpse", 22, 460 if s < 0 else 280)
        with K.at(T(-.55, H * .42, .03)):
            sinews(K, 1.3, 1.0, 6 if s < 0 else 2, .032, seed=9)
        festoon(K, (-1.10, H - .20, .06), (-.10, H - .38, .06), .16, .15, 2, .18, (0, 0, 1), (0, -1, 0))
        festoon(K, (.28, H - .20, .06), (1.35, H - .16, .06), .20, .15, 2, .18, (0, 0, 1), (0, -1, 0))
        K.box((.20, H * .48, .02), (.05, H * .80, .05), "iron", .01)
        for q in range(3):
            K.box((.24, H * .50 + q * .15, .04), (.16, .08, .07), "dark", .01)
        with K.at(T(w0 - .10, .22, .05), rz(180 - 52)):
            arrow(K, .78, .40, h=.07)
    K.box(((XM + XR) / 2, -1.54, 1.24), (XR - XM + .04, .18, .13), "gold", .03)
    with K.at(T(0, -1.60, 1.19), FRONT):
        for i in range(6):
            tooth(K, (XM + .28 + i * .50, 0), (0, -1), .14)
    K.box(((XM + XR) / 2, -1.48, .85), (XR - XM, .10, .74), "hide", .02)
    K.box((.20, -1.54, .28), (1.22, .30, .66), "iron", .05)
    for x in (-.12, .22):
        K.box((x, -1.70, .38), (.18, .03, .10), "rust", .01)
    with K.at(rz(0)):
        K.prism([(.62, -1.40), (.86, -1.76), (XR, -1.76), (XR, -1.40)], -.10, 1.0, "iron", .05)
        for i in range(5):
            with K.at(T(.74, -1.60, .34 + i * .10), rz(-56)):
                K.box((0, 0, 0), (.30, .06, .045), "dark", 0)
        K.box((1.75, -1.765, .58), (1.36, .04, .40), "gore", .015)
        studs(K, [(x, -1.78, z) for x in (1.0, 2.5) for z in (.2, .9)], .035, "steel", (0, -1, 0))
        for x in (1.15, 1.75, 2.35):
            K.box((x, -1.60, 1.02), (.36, .20, .07), "dark", .02)
    K.box(((XM + XR) / 2, -1.62, -.03), (XR - XM, .34, .14), "gold", .03)
    for i in range(6):
        x = XM + .28 + i * .52
        with K.at(T(0, -1.79 if x > .8 else -1.72, .02), FRONT):
            tooth(K, (x, 0), (0, 1), .19)
    with K.at(T(XM, -1.50, 0)):                             # seam post
        K.box((0, -.08, .60), (.12, .22, 1.40), "gold", .03)


def ridge():
    for s in (1, -1):
        K.box((0, s * .44, 2.80), (5.3, .16, .12), "iron", .04)
        K.box((0, s * .345, 2.80), (5.3, .05, .09), "rust", .01)
        studs(K, [(-2.5 + i * .5, s * .44, 2.86) for i in range(11)], .03)
    K.box((0, 0, 2.775), (5.3, .60, .06), "dark", .01)
    for i in range(16):
        x = -2.45 + i * .325
        if abs(x - .54) > .45:
            K.box((x, 0, 2.81), (.12, .5, .07), "iron", .015)
    for x in (-2.36, -1.85, -1.31, -.79, -.31, 1.29, 1.72, 2.13):
        spear(K, (x, 0, 2.80), .88 if x > -1.8 else 1.10)
    with K.at(T(-2.105, .0, 3.74), rx(90)):                  # flayed standard between the first two
        flayed(K, .50, .80, off=.03)
    K.tube([(-2.36, 0, 3.72), (-1.85, 0, 3.72)], .025, "rust", 6)
    # shrine with the trophy pole
    with K.at(T(.54, .02, 0)):
        K.plate([Vector(v) for v in ngon(8, .74, 22.5)], [(0, 2.60, "iron"), (0, 2.90, "iron"), (.13, 3.03, "iron"), (.2, 3.03, "iron")], .02, 1)
        for M in radial(4, 0):
            with K.at(M):
                for q in (-.12, 0, .12):
                    K.box((.70, q, 2.84), (.05, .06, .12), "dark", 0)
        K.revolve([(.44, 3.0), (.44, 3.06, "dark"), (.40, 3.08, "dark"), (.40, 3.24, "dark"), (.46, 3.27, "gold"), (.46, 3.34, "gold"), (.40, 3.38, "gold"), (.36, 3.34, "gold"), (.34, 3.30, "dark"), (.01, 3.30, "dark")], "iron", 10, start=18)
        for M in radial(10, 0):
            with K.at(M, T(.445, 0, 3.27), rz(90), rx(90)):
                tooth(K, (0, 0), (0, -1), .12)
        pulse("bowl", (0, 0, 3.27), (0, 0, .045))
        with K.on("bowl"):
            K.revolve([(.33, 3.26), (.33, 3.285), (.01, 3.285)], "forge", 14)
        skull_pole(K, (0, 0, 3.28), 1.28, .38)
        skull(K, (.10, -.12, 3.42), .24, (.3, -1, .1))
        skull(K, (-.14, .02, 3.42), .22, (-1, -.3, .1))


# ---- the pad ------------------------------------------------------------------------------------------------------------------
R, PY = 3.40, -1.90                                          # half width over the flats, middle
HL8 = R * math.tan(radians(22.5))                            # half a side
LANE = 2.35                                                  # free to each side of the way out
CUT = .488                                                   # where the four slanting sides part, along them: its inner corner is at x = 2.38
HINGE, HZ = 2.86, .50
JAW = {1: "jawR", -1: "jawL"}
LEAF = {1: "leafR", -1: "leafL"}
corner = lambda k, f=R: Vector((f / cos(radians(22.5)) * cos(radians(22.5 + 45 * k)), f / cos(radians(22.5)) * sin(radians(22.5 + 45 * k))))


def jaw_at(k, y):
    """Side k of the pad (45 degrees each, 6 = front), y along it: the jaw this place belongs to, or None for the fixed rim."""
    if k == 6:
        return JAW[1 if y > 0 else -1]
    if k == 7 and y < CUT or k == 1 and y > -CUT:
        return JAW[1]
    if k == 5 and y > -CUT or k == 3 and y < CUT:
        return JAW[-1]


on = lambda name: K.on(name) if name else nullcontext()


def belt(path, steps, g=.005):
    """Solid with the closed section steps = [(inset, z, material of the band leading here)] along part of the pad's outline. path = [(point on the outline, None for a corner or the
    outward normal for a cut across a side)]; g = gap left at both ends."""
    n, m, V = len(path), len(steps), []
    for i, z, _ in steps:
        L = [p * (R - i) / R if d is None else p - Vector(d) * i for p, d in path]
        L[0] = L[0] + (L[1] - L[0]).normalized() * g
        L[-1] = L[-1] + (L[-2] - L[-1]).normalized() * g
        V += [(p.x, p.y, z) for p in L]
    F, M = [], []
    for j in range(m):
        k = (j + 1) % m
        for i in range(n - 1):
            F.append((j * n + i, j * n + i + 1, k * n + i + 1, k * n + i)); M.append(steps[k][2])
    F += [tuple(j * n for j in range(m)), tuple(j * n + n - 1 for j in range(m))[::-1]]
    M += ["dark", "dark"]
    K.emit(V, F, M)


UPPER = [(0, .20, "gold"), (.05, .24, "gold"), (.07, .23, "iron"), (.36, .58, "iron"), (.42, .62, "iron"), (.52, .62, "iron"), (.54, .59, "iron")]
RIM = [(.10, G, "dark"), (0, -.08, "gold")] + UPPER + [(.54, FL - .06, "gored")]
RIMJ = [(.12, FL + .015, "dark"), (0, -.03, "gold")] + UPPER + [(.54, .36, "gored"), (.44, FL + .015, "gored")]


def rim():
    for k in range(8):
        n, t = Vector((cos(radians(45 * k)), sin(radians(45 * k)))), Vector((-sin(radians(45 * k)), cos(radians(45 * k))))
        cuts = {1: [-CUT], 3: [CUT], 5: [-CUT], 6: [0], 7: [CUT]}.get(k, [])
        ends = [(corner(k - 1), None)] + [(n * R + t * c, n) for c in cuts] + [(corner(k), None)]
        for a, b in zip(ends, ends[1:]):
            y = ((a[0] + b[0]) / 2).dot(t)
            j = jaw_at(k, y)
            with on(j):
                belt([a, b], RIMJ if j else RIM)
        with K.at(rz(45 * k)):
            for y in {1: (-.82, .62), 3: (-.62, .82), 5: (-.82, .62), 7: (-.62, .82)}.get(k, (-.62, .62)):        # latches in the rim, teeth on the skirt
                with on(jaw_at(k, y)):
                    K.box((R - .47, y, .60), (.12, .30, .07), "dark", .015)
            for y in (-.13, .13) if k == 6 else (0,):
                with on(jaw_at(k, y)):
                    K.box((R - .47, y, .62), (.20, .16, .10), "iron", .03)
            M2, w0, w1, H = quad((R - .07, -1.3, .23), (R - .07, 1.3, .23), (R - .36, -1.2, .58), (R - .36, 1.2, .58))
            for y in (-.84, -.28, .28, .84) if k == 6 else (-.84, 0, .84):
                with on(jaw_at(k, y)), K.at(M2):
                    tooth(K, (y, -.02), (0, 1), .24 if abs(y) < .5 else .20)
            for y in (-.42, .42):
                with on(jaw_at(k, y)), K.at(M2):
                    studs(K, [(y, H * .62, .0)], .035, "dark")


def arrows_out():
    """The eight great arrows outside; each holds a glowing one that grows out of it when its eighth of a unit is made."""
    for k in range(8):
        j = {5: JAW[-1], 6: JAW[1]}.get(k)
        with K.at(rz(22.5 + 45 * k), T(R + .06, 0, .11), ry(5)):
            with on(j):
                arrow(K, 1.08, .78, h=.10, stem=.50)
                K.box((.05, 0, .02), (.36, .46, .22), "dark", .04)
            i = (5, 4, 3, 2, 1, 0, 7, 6).index(k)
            name = f"make{i}"
            K.part(name, (.18, 0, .07))
            up = dict(move=(0, 0, .055))
            K.key("make", name, (0, dict(up, size=NO)), (i, dict(up, size=NO)), (i + 1, up), (8, up), ease=False)
            with K.on(name):
                flat_arrow(1.08, .78, .50, .045, .045, .085, "glow")
            K.aside.add(name)
            if j:
                K.under(name, j)


def flat_arrow(L, w, stem, d, z0, z1, mat, neck=.42):
    """The outline of arrow(), d further in."""
    P = [(0, -w * stem * .5), (L * neck, -w * stem * .5), (L * (neck - .12), -w * .5), (L, 0), (L * (neck - .12), w * .5), (L * neck, w * stem * .5), (0, w * stem * .5)]
    K.prism([tuple(p) for p in inset(P, d)], z0, z1, mat, 0)


def posts():
    P = [Vector((*corner(k, R - .21), .50)) for k in range(8)]
    for k, q in enumerate(P):
        with on({5: JAW[-1], 6: JAW[1]}.get(k)), one(K):
            K.box((q.x, q.y, .60), (.20, .20, .16), "dark", .03, rz(22.5 + 45 * k))
            if k in (5, 7):
                skull_pole(K, q, .98, .32, (.6, -.7, 0))
            else:
                spear(K, q, 1.12)
    up = Vector((0, 0, .86))
    for a, b in ((4, 3), (7, 0)):
        with one(K):
            K.cable(P[a] + up, P[b] + up, .42, .032, "dark", 6, 8)
    K.cable(P[2] + up, (-.14, P[2].y + .05, 1.62), .30, .032, "dark", 6, 6)     # tied to the spire
    for k, s in ((5, -1), (6, 1)):                           # the rope across the front is parted in the middle
        q = P[k] + up
        with K.on(JAW[s]):
            K.tube([q, (q.x - s * .5, q.y, q.z - .30), (s * .03, q.y, q.z - .42)], .032, "dark", 6, 5)
    with K.at(T((P[3].x + P[4].x) / 2, 0, .98), rz(-90), rx(90)):
        flayed(K, .44, .42, off=.0, face=False)


Q = 1.18                                                      # the star door against the old one
ZIG = [(0, -2.83), (0, -1.32 * Q), (.36 * Q, -.92 * Q), (.36 * Q, .92 * Q), (0, 1.32 * Q), (0, 2.83)]


def half(s, f, g):
    """Half of the octagon f on side s of the crooked seam, g away from it."""
    t = f * math.tan(radians(22.5))
    seam = [(x + s * g, max(-f, min(f, y))) for x, y in ZIG]
    return seam + [(s * t, f), (s * f, t), (s * f, -t), (s * t, -f)]


def disc(s, r, g=.03):
    """Half disc on one leaf, r about the middle."""
    k0, k1 = Vector((.36 * Q, .92 * Q)), Vector((0, 1.32 * Q))       # the seam leaves the disc on its slanting part
    e = next(q for q in (k0.lerp(k1, i / 200) for i in range(201)) if q.length > r - .001)
    a = atan2(e.y, e.x)
    seam = [(e.x, -e.y), (.36 * Q, -.92 * Q), (.36 * Q, .92 * Q), (e.x, e.y)]
    n, a1 = (10, -a) if s > 0 else (18, 2 * pi - a)
    return [(x + s * g, y) for x, y in seam] + [(r * cos(a + (a1 - a) * i / n), r * sin(a + (a1 - a) * i / n)) for i in range(1, n)]


def leaves():
    for s in (1, -1):
        leaf = LEAF[s]
        with K.on(leaf):
            K.prism(half(s, 2.82, .03), .34, .435, "iron", .02)
            K.prism(half(s, 2.54, .03), .42, .475, "hide", .015)
            path = [(Vector((s * .03, -R)), (0, -1))] + [(corner(k), None) for k in ((6, 7, 0, 1) if s > 0 else (5, 4, 3, 2))] + [(Vector((s * .03, R)), (0, 1))]
            belt(path, [(.90, .42, "dark"), (.59, .42, "dark"), (.60, .45, "gold"), (.64, .53, "gold"), (.76, .53, "gold"), (.84, .47, "gold"), (.90, .455, "gold")], 0)
            K.prism(disc(s, 1.30 * Q), .44, .52, "iron", .015)
            K.prism(disc(s, 1.22 * Q), .46, .56, "slate", .015)
            under(s)
        # the seam: a strip on each leaf that lies inside it
        name = f"seam{s}"
        K.part(name, (s * .2, 0, .45))
        K.key("work", name, (0, dict(move=(0, 0, .085))), (4, dict(move=(0, 0, .085))))
        K.under(name, leaf); K.aside.add(name)
        sx = lambda y: .36 * Q * (1 - (y - .92 * Q) / (.40 * Q))      # the slanting part of the seam; on the round plate the strip lies higher
        e = next(y for y in (1.55 - i * .01 for i in range(60)) if Vector((sx(y) + .21, y)).length < 1.22 * Q - .01)
        o = s * .155
        P = [(0, -2.42, .425), (0, -1.32 * Q, .425), (sx(e + .03), -e - .03, .425), (sx(e - .05), -e + .05, .51), (.36 * Q, -.92 * Q, .51)]
        P = P + [(x, -y, z) for x, y, z in P[::-1]]
        with K.on(name):
            K.sweep([(x + o, y, z) for x, y, z in P], [(-.055, -.022), (.055, -.022), (.055, .022), (-.055, .022)], "glow")
    for k, M in enumerate(radial(8, 22.5)):
        s = 1 if k in (0, 1, 6, 7) else -1
        with K.at(M, T(1.34 * Q, 0, .47)):
            with K.on(LEAF[s]):
                arrow(K, .84 * Q, .72 * Q, h=.07, stem=.42)
            name = f"fire{k}"
            K.part(name, (.45, 0, .045))
            up = (0, 0, .05)
            K.key("work", name, *[(i, dict(move=up, size=(1, .72)[(i + k) % 2])) for i in range(5)])
            with K.on(name):
                flat_arrow(.84 * Q, .72 * Q, .42, .05, .03, .058, "forge")
            K.under(name, LEAF[s]); K.aside.add(name)
    with K.on(LEAF[-1]):
        with K.at(T(-.40 * Q, 0, .555), rz(184)):
            eye_star(K, .54 * Q, h=.05)
    for y in (-.62, .62):
        with K.on(LEAF[1]):
            K.box((.20 + .36 * Q, y, .57), (.20, .12, .06), "dark", .02)


def under(s):
    """What one sees of a leaf when it stands open: flesh with ribs, fire between them, fangs along the seam. The left one reaches under the seam and keeps it dark."""
    K.prism(half(s, 2.66, -.07 if s < 0 else .09), .295, .345, "flesh", 0)
    for i in range(6):
        y = -2.05 + i * .82
        x0, x1 = s * .30 + (.30 if abs(y) < 1.3 else 0), s * min(2.55, 3.55 - abs(y))
        K.tube([(x0, y, .285), ((x0 + x1) / 2, y, .235), (x1, y, .285)], [.045, .08, .06], "bone", 5, 3)
        if i < 5:
            y += .41
            x0, x1 = s * .45 + (.25 if abs(y) < 1.3 else 0), s * min(2.45, 3.4 - abs(y))
            K.box(((x0 + x1) / 2, y, .292), (abs(x1 - x0), .13, .03), "rift", 0)
    for i in range(10):
        y = -2.25 + i * .5
        x = s * .16 + (.36 * Q if abs(y) < 1.1 else .18 if abs(y) < 1.4 else 0)
        with K.at(aim((x, y, .30), (x + s * .05, y, 0))):
            K.revolve([(.075, 0), (.045, .11), (.004, .225)], "bone", 5)


def pit():
    """Floor of the pit and the ramp that leads out of it between the ends of the rim."""
    K.prism([tuple(corner(k, 3.28)) for k in range(8)], G, .015, "dark", 0)
    K.loft([[(x, y - PY, z) for y, z in ((-3.9, G), (-3.9, .012), (-4.79, .012), (-5.85, G + .012), (-5.85, G))] for x in (-LANE - .01, LANE + .01)], "iron")
    K.box((0, .05, .022), (4.3, 4.9, .02), "rift", 0)         # embers under the slabs; always covered while the door is shut
    rng = random.Random(4)
    y = 2.62
    while y > -2.75:                                           # slabs, row by row
        d = rng.uniform(.52, .74)
        x = -2.32
        wide = min(2.32, 4.02 - abs(y - d / 2) - .15) if y > 0 else 2.32
        x = -wide
        while x < wide - .1:
            w = min(rng.uniform(.7, 1.3), wide - x)
            w = wide - x if wide - x - w < .45 else w
            K.box((x + w / 2, y - d / 2, .030), (w - .07, d - .07, .04), rng.choice(("slate", "slate", "gored")), 0, rz(rng.uniform(-1.6, 1.6)))
            x += w
        y -= d
    for i in range(5):                                         # treads of the ramp
        y = -4.90 - i * .21
        K.box((0, y - PY, FL - (-4.79 - y) * .179 - .018), (4.5, .10, .04), "steel" if i % 2 else "dark", 0, rx(10))
    for s in (1, -1):                                          # both sides of the lane: skulls between ribs, a chain before them
        for i in range(4):
            y = -1.20 + i * .80
            K.tube([(s * 2.84, y, FL - .02), (s * 2.66, y, .15), (s * 2.70, y, .30)], [.07, .06, .02], "bone", 5, 2)
            if i < 3:
                skull(K, (s * 2.72, y + .40, FL + .12), .27, (-s, 0, .25))
        chain(K, [(s * 2.52, -1.2, FL + .03), (s * 2.44, 0, FL + .03), (s * 2.54, 1.2, FL + .03)], .24, "steel")
    for i in range(5):
        x = -.88 + i * .44
        skull(K, (x, 2.80, FL + .11), .27, (0, -1, .25))
    for x in (-1.15, 1.15):
        K.tube([(x, 2.84, FL - .02), (x * .99, 2.72, .15), (x, 2.74, .30)], [.07, .06, .02], "bone", 5, 2)


def pad():
    with K.at(T(0, PY, 0)):
        with lamps(K, "lamp"), pieces(K, "pit", 0, .09, sink=.6, dur=.09):
            pit()
        for s in (1, -1):
            K.door(JAW[s], (s * HINGE, 0, HZ), turn=s * 102, axis=(0, 1, 0), seconds=.9)
            K.part(LEAF[s], (s * HINGE, 0, HZ))
            K.under(LEAF[s], JAW[s])
            wide = dict(move=(s * .15, 0, 0), turn=s * 9, axis=(0, 1, 0))
            K.key("work", LEAF[s], (0, {}), (.4, {}), (1.6, wide), (2.3, wide), (3.5, {}), (4, {}))
            a = .60 if s < 0 else .635
            put(K, JAW[s], a, a + .05, move=(s * .5, -1.4, 1.2), new=False)
            a = .69 if s < 0 else .735
            put(K, LEAF[s], a, a + .06, move=(s * .8, 0, 2.2), turn=s * 14, axis=(0, 1, 0), new=False)
            K.aside.update((JAW[s], LEAF[s]))
        with pieces(K, "rim", .06, .24, sectors(8, mid=(0, PY)), sink=1.0, dur=.06):
            rim()
        with pieces(K, "arrow", .56, .68, sectors(8, start=22.5, mid=(0, PY)), out=1.3, up=.9, mid=(0, PY), tilt=20):
            arrows_out()
        with pieces(K, "post", .70, .82, sectors(8, start=22.5, mid=(0, PY)), out=.5, up=1.7, mid=(0, PY)):
            posts()
        leaves()
    rift(K, "rift", (0, -1.75, -.10), 1.72, up=.145, clip="door", n=18)
    rift(K, "heart", (0, -1.75, -.12), .74, up=.20, clip="door", mat="glow", hot="glow", n=12, turns=.25)


def limbs():
    """Three daemon limbs out of cracked pits beside the lane; they sway slowly."""
    for name, x, y, turn, pts, ax in (("tent_1", -3.12, -4.78, 180, [(0, 0, -.1), (-.10, -.06, .45), (.02, .02, .90), (.34, -.18, 1.16), (.62, -.40, 1.10)], (1, .5, 0)),
                                      ("tent_2", 3.16, -4.36, 180, [(0, 0, -.1), (.12, -.02, .40), (.0, .02, .80), (-.08, .05, 1.15), (.06, .0, 1.55)], (.4, 1, 0)),
                                      ("tent_3", 2.98, 1.74, -30, [(0, 0, -.1), (-.16, .05, .42), (-.10, .08, .85), (.26, .20, 1.22), (.72, .42, 1.30)], (1, -.4, 0))):
        i = int(name[-1]) - 1
        K.mover(name, (x, y, .05), ax, sway=7, seconds=8)
        with K.at(T(x, y, 0), rz(turn)):
            with pieces(K, f"hole{i}", .52 + i * .03, .58 + i * .03, sink=.5, dur=.06):
                K.revolve([(.54, -.10, "rust"), (.54, .03, "rust"), (.46, .13, "rust"), (.34, .15, "rust"), (.24, .06, "flesh"), (.05, -.04, "dark")], "rust", 6, start=12)
                for M in radial(9, 5):
                    with K.at(M):
                        hook(K, (.37, 0, .12), (-.75, 0, .75), .20, .045, (0, 0, .03), "bone", 1)
                for M in radial(6, 42):
                    with K.at(M):
                        K.box((.50, 0, .04), (.16, .20, .16), "rust", .03, rz(8))
            with K.on(name):
                tentacle(K, pts, .20, "rust")
        grow(K, name, .78 + i * .03, .86 + i * .03, new=False)


def tower():
    with K.at(W), pieces(K, "spire", .38, .58, lambda c: (sum(c.z > z for z in (1.05, 5.10)),), out=0, up=1.8, dur=.07):
        with K.at(T(.13, -1.63, -.05)):
            spire(K, 7.78, foot=(0, 1.62))
        for s in (1, -1):
            with K.at(T(.13 + s * .42, -1.80, .06), rz(0 if s > 0 else 180), ry(6)):
                arrow(K, .62, .50, h=.08, stem=.5)
            K.box((.13 + s * .44, -1.62, .08), (.14, 1.5, .26), "iron", .04)
            K.box((.13 + s * .52, -1.05, .10), (.05, .30, .12), "gold", .01)
        K.prism([(-.62, -2.98), (.88, -2.98), (.70, -2.38), (-.44, -2.38)], -.10, .62, "iron", .06)
        K.prism([(-.40, -2.9), (.66, -2.9), (.54, -2.5), (-.28, -2.5)], .60, .74, "dark", .03)
        for x in (-.2, .13, .46):
            K.box((x, -2.42, .30), (.16, .14, .40), "dark", .03)


LIGHTS(K, "lamp", .94)
hall(); pad(); limbs(); tower()
show_tally(K, count)
finish(K, tris=(2000, 44990))
