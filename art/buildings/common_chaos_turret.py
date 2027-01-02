"""Shared by bld_turret and bld_turret_missile: bunker base, turning body, gun housing with the two daemon-mouthed barrels."""
import common_chaos as C
from common_chaos import *
from staged import BT, NO, one, pieces

X0, Y0, Y1, Z0 = 1.66, -1.56, 1.76, -.08              # foot of the bunker
X1, YA, YB, Z1 = 1.14, -1.0, 1.24, .76                # its upper edge


# ---- stages (also for the listening posts and the dreadclaw) -------------------------------------------------------------
def steps(K, name, a, b, **k):
    """pieces() in the order in which they are built: every `with one(K):` inside is one piece."""
    n = [0]

    def cell(c):
        n[0] += 1
        return n[0]
    return pieces(K, name, a, b, cell, order=lambda c, p: c, **k)


@contextmanager
def ember(K, name, c, up, lo=.85, hi=1.0, secs=6, under=None, flash=.92):
    """Glow built hidden inside a solid at c. Clip "study": lifted out by `up`, swelling from lo to hi and back (numbers, or (x, y, z) along the world's axes). At the end of
    "build" it lights up once and sinks back (flash = when). under = the bone it turns with."""
    u = Vector(up)
    K.part(name, c)
    K.key("study", name, (0, dict(move=u, size=lo)), (secs / 2, dict(move=u, size=hi)), (secs, dict(move=u, size=lo)))
    K.key("build", name, (0, dict(move=u, size=NO)), (flash * BT, dict(move=u, size=NO)), ((flash + .025) * BT, dict(move=u, size=hi)), ((flash + .045) * BT, dict(move=u, size=hi)), (.995 * BT, {}))
    K.aside.add(name)
    if under:
        K.under(name, under)
    with K.on(name):
        yield


def apart(K):
    """Just before finish(): every joint's parts are shifted by its own 0.04 to 0.2 mm, else corners that two pieces share are welded and the faces stretch between them."""
    for v in K.bm.verts:
        i = v[K.lay]
        v.co += Vector((i % 5, i // 5 % 5, i // 25)) * 4e-5


def wedge(K, a, b, c, d, mat, k=.8, mid=(0, 0), foot=0.0, e=.002):
    """Wall slab: outer face a b (below) c d (above, c over a), its inner face at k of the way from the middle; foot = upright strip of that height under it."""
    a, b, c, d = map(Vector, (a, b, c, d))
    o = lambda z: Vector((*mid, z))

    def sec(p, q):
        g = (q - p).normalized() * e
        p, q = p + g, q - g
        return [p, q, o(q.z) + (q - o(q.z)) * k, o(p.z) + (p - o(p.z)) * k]
    low = [sec(a - Vector((0, 0, foot)), b - Vector((0, 0, foot)))] if foot else []
    K.loft(low + [sec(a, b), sec(c, d)], mat)


P0, P1 = [(-X0, Y0), (X0, Y0), (X0, Y1), (-X0, Y1)], [(-X1, YA), (X1, YA), (X1, YB), (-X1, YB)]
B, U = [Vector((*q, Z0 + .03)) for q in P0], [Vector((*q, Z1)) for q in P1]
F = [quad(B[i], B[(i + 1) % 4], U[i], U[(i + 1) % 4]) for i in range(4)]


def heart(K):
    """Dark body that the plates are leaned on; not seen when they stand."""
    K.loft([[(x * .86, y * .86, Z0 - .04) for x, y in P0], [(x * .86, y * .86, Z1 - .02) for x, y in P1]], "dark")


def bunker(K):
    """Everything that stands still."""
    for i in (2, 1, 3, 0):
        with one(K):
            wall(K, i)
    with one(K):
        deck(K)
    with one(K):
        louvres(K)
    rear_box(K)
    for s in (1, -1):
        with one(K):
            straps(K, s)
        with one(K):
            flankface(K, s)
        with one(K):
            reliquary(K, s)
    ramp(K)


def wall(K, i):
    """One sloping side with its gold corners and its panels."""
    wedge(K, B[i], B[(i + 1) % 4], U[i], U[(i + 1) % 4], "gold", .8, foot=.07)
    for i in (i,):                                           # ridge of the corner, foot rail
        a, b = B[i], U[i]
        K.tube([a.lerp(b, .0), b], [.055, .055], "gold", 6)
        K.ball(tuple(b), .085, "gold", 8, 5)
        M, w0, w1, H = F[i]                                  # broad corner plates, wide at the foot
        with K.at(M):
            for s in (1, -1):
                q = [(s * (w0 - .02), .0), (s * (w1 - .02), H - .03), (s * (w1 - .10), H - .03), (s * (w0 - .30), .0)]
                K.prism(q, -.02, .045, "gold", .02)
                C.studs(K, [(s * (w0 - .17), .08, .045), (s * (w0 * .72 + w1 * .28 - .13), H * .28, .045)], .028, "dark")
    # front and back: a field on either side of the ramp / the rear box
    half = {0: .64, 2: .72}.get(i)
    if half:
        M, w0, w1, H = F[i]
        for s in (1, -1):
            with K.at(M, scale(s, 1, 1)):
                C.panel(K, [(half - .04, .0), (w0 - .32, .0), (w1 - .12, H - .02), (half - .04, H - .02)], .085, .05, "gore", teeth=(0, 1) if i == 0 else (0,), under=.03, sink=.012)
                if i == 0:
                    with K.at(T(.98, H * .52, .015), rz(-14)):
                        C.horror(K, .46, "corpse", 3 + s, 360 if C.LOW else 480)
    else:                                                    # sides: one long field
        k = 1 if i == 1 else -1                              # local x runs to +y on the right side, to -y on the left
        M, w0, w1, H = F[i]
        with K.at(M):
            C.panel(K, [(-w0 + .42, .0), (w0 - .32, .0), (w1 - .12, H - .02), (-w1 + .12, H - .02)], .085, .05, "gore", teeth=(), under=.03, sink=.012)
            C.tooth(K, (k * -.15, H - .09), (0, -1), .2, z=.02)


def straps(K, s):
    M, w0, w1, H = F[1] if s > 0 else F[3]
    k = s
    if True:
        with K.at(M):
            for yy in (.93, -.72):
                x = k * (yy - .1)
                with K.at(T(x, 0, .0)):
                    K.box((0, H * .49, .035), (.20, H * 1.04, .09), "dark", .02)
                    for q in (-1, 1):
                        K.box((q * .125, H * .49, .05), (.055, H * 1.06, .14), "gold", .02)
                    for z in range(6):
                        K.box((0, .15 + z * .145, .085), (.15, .045, .03), "iron", .01)
                    for z in (.22, .80):
                        C.thorn(K, (0, z, .10), (0, .18, 1), .44, .06)
                for q in range(3):                            # slots beside the straps
                    for e in (-.24, .24):
                        K.box((x + e, .36 + q * .13, .025), (.10, .07, .05), "iron", .01)


def flankface(K, s):
    M, w0, w1, H = F[1] if s > 0 else F[3]
    with K.at(M, T(s * -.26, H * .52, .01)):
        C.horror(K, .66, "corpse", 7 + s, 560 if C.LOW else 720)


SLOW = [(-.62, -.98), (.62, -.98), (1.07, -.52), (1.07, 1.14), (-1.07, 1.14), (-1.07, -.52)]
STOP = [(-.52, -.80), (.52, -.80), (.86, -.40), (.86, .96), (-.86, .96), (-.86, -.40)]


def deck(K):
    K.plate([(-1.16, -1.02), (1.16, -1.02), (1.16, 1.26), (-1.16, 1.26)], [(.02, Z1 - .12, "gold"), (0, Z1 - .02, "gold"), (.02, Z1 + .03, "gold"), (.10, Z1 + .03, "gold"), (.12, Z1 + .012, "iron"), (.14, Z1 + .012, "iron")], .05, 1)


def louvres(K):
    """Louvred skirt under the turret."""
    low, top = SLOW, STOP
    K.loft([[(x, y, Z1 - .02) for x, y in low], [(x * .985, y * .985, Z1 + .05) for x, y in low], [(x, y, 1.0) for x, y in top], [(x * .93, y * .93, 1.03) for x, y in top]], "iron")
    n = len(low)
    for i in (1, 2, 4, 5):
        M, w0, w1, H = quad((*low[i], Z1), (*low[(i + 1) % n], Z1), (*top[i], 1.0), (*top[(i + 1) % n], 1.0))
        with K.at(M):
            for q in ((-.55, -.47, -.12, -.04, .04, .12) if w0 > .6 else (-.08, 0, .08)):
                K.box((q, H * .52, .0), (.045, H * .56, .07), "dark", .01)
                K.box((q + .035, H * .52, .01), (.018, H * .6, .08), "steel", 0)
            if w0 > .6:
                K.tube([(-.38, .03, .03), (-.38, H * .5, .035), (-.2, H * .5, .035)], .022, "rust", 6, 6)
                K.tube([(.2, H * .3, .035), (.42, H * .3, .035), (.42, H * .85, .03), (.62, H * .85, .02)], .022, "rust", 6, 8)
                K.tube([(.2, H * .5, .035), (.36, H * .5, .035), (.36, H * .95, .02)], .018, "flesh", 6, 6)
    for s in (1, -1):
        with K.at(T(s * .80, .86, 1.03)):
            K.box((0, 0, 0), (.34, .42, .10), "iron", .035)
            K.box((0, 0, .05), (.24, .32, .04), "dark", .02)
            C.studs(K, [(x, y, .05) for x in (-.14, .14) for y in (-.18, .18)], .018)
    K.cyl((0, .19, .98), (0, .19, 1.06), .70, "dark", n=24, bevel=.02)


def embers(K, yaw="emplacement_turret"):
    """Glow while an upgrade is bought: between the louvres of the skirt, round the cupola and under its star."""
    k, m = .93, Vector((0, .15))
    at = lambda q, f, z: (q[0] * f, m.y + (q[1] - m.y) * f, z)
    with ember(K, "em_skirt", (0, m.y, .88), (0, 0, 0), lo=(1.055, 1.055, 1), hi=(1.104, 1.10, 1)):
        K.loft([[at(q, k * .985, Z1 + .055) for q in SLOW], [at(q, k, .985) for q in STOP]], "rift")
    with ember(K, "em_star", (0, .19, 1.52 + .09), (0, 0, .075), lo=.55, secs=6, under=yaw), K.at(T(0, .19, 1.52)):
        K.revolve([(.33, .030, "forge"), (.345, .040, "rift"), (.345, .055, "rift"), (.20, .057, "rift"), (.01, .058, "glow")], "forge", 20)
    with ember(K, "em_ring", (0, .19, 1.52), (0, 0, 0), lo=(1.14, 1.14, 1), hi=(1.36, 1.36, 1), under=yaw), K.at(T(0, .19, 1.52)):
        K.revolve([(.40, -.02), (.555, -.02), (.555, .018), (.52, .03), (.40, .03), (.40, -.02)], "rift", 20, caps=False)


def reliquary(K, s):
    """Riveted box on the flank: a flask on the left one, skulls on the right one, a tongued trophy on both."""
    with K.at(scale(s, 1, 1)):
        K.box((1.46, .50, .32), (.54, .46, .78), "iron", .035)
        K.box((1.46, .50, .72), (.40, .32, .06), "dark", .02)
        for z in (.05, .22, .39, .56):
            C.studs(K, [(1.73, .50 + y, z + .02) for y in (-.18, .18)], .026, "steel", (1, 0, 0))
        C.studs(K, [(1.46 + x, .50 + y, .71) for x in (-.22, .22) for y in (-.17, 0, .17)], .022)
        C.skull(K, (1.76, .50, .46), .27, (1, 0, 0), "bone")
        K.tube([(1.82, .50, .36), (1.87, .52, .22), (1.83, .49, .06)], [.045, .04, .008], "flesh", 6, 5, flat=1.6)
        K.box((1.46, .27, .34), (.24, .03, .3), "rust", .01)
        if s < 0:
            with K.at(T(1.46, .50, .74)):
                K.revolve([(.13, 0, "gold"), (.13, .04, "gold"), (.11, .05, "rust"), (.115, .15, "rust"), (.075, .19, "gold"), (.05, .2, "gold"), (.045, .25, "gold"), (.005, .25, "gold")], "rust", 8)
        else:
            for (x, y, z), f in (((1.40, .42, .80), (.5, -1, .4)), ((1.52, .58, .80), (1, .4, .4)), ((1.44, .53, .95), (.8, -.7, .3))):
                C.skull(K, (x, y, z), .22, f)


def ramp(K):
    """Armoured ramp under the guns: studded rails, a stretched face, chains and four spikes."""
    M, w0, w1, H = quad((-.60, -1.80, -.02), (.60, -1.80, -.02), (-.60, -1.0, .84), (.60, -1.0, .84))
    with K.at(M), one(K):
        K.box((0, H / 2, -.10), (1.22, H, .26), "iron", .04)
        for s in (1, -1):
            K.box((s * .55, H / 2, .04), (.15, H * 1.01, .16), "iron", .035)
            K.box((s * .635, H / 2, .01), (.03, H * .98, .12), "gold", .01)
            C.studs(K, [(s * .55, .10 + i * .165, .115) for i in range(7)], .036)
            for y in (.24, 1.02):
                C.thorn(K, (s * .36, y, .02), (0, .1, 1), .40, .06)
        for i in range(3):
            K.box((0, H - .10 - i * .055, .035), (.5, .025, .04), "dark", 0)
    with K.at(M), one(K):
        with K.at(T(0, .98, .03)):                            # face skin on a frame
            K.box((0, -.06, .02), (.50, .46, .06), "rust", .02)
            C.skull(K, (0, -.05, .06), .40, (0, 0, 1), "corpse", up=(0, 1, 0))
            for x in (-1, 1):
                K.tube([(x * .12, .05, .08), (x * .22, .10, .06), (x * .27, .2, .02)], [.05, .03, .006], "corpse", 5, 5)
                K.tube([(x * .12, -.2, .08), (x * .24, -.24, .06), (x * .28, -.34, .02)], [.05, .03, .006], "corpse", 5, 5)
        K.box((0, .37, .08), (.62, .40, .18), "iron", .035)
        K.box((0, .37, .17), (.52, .30, .03), "dark", .01)
        for y, sag in ((.52, .07), (.36, .10)):
            C.festoon(K, (-.40, y, .16), (.40, y, .16), sag, .085, 0, face=(0, 0, 1), down=(0, -1, 0))
        for x, y in ((0, .47), (-.05, .26), (-.36, .56), (.36, .56), (-.38, .36), (.38, .36)):
            C.skull(K, (x, y, .20 if abs(x) < .2 else .10), .15, (.1, 0, 1), "gold", up=(0, 1, 0))


def rear_box(K):
    """Ammunition crate at the back."""
    with one(K):
        K.box((0, 1.42, .515), (1.32, .70, 1.17), "iron", .03)
        K.plate(rect(1.44, .76, 0, 1.42), [(.03, 1.03, "gold"), (0, 1.05, "gold"), (0, 1.13, "gold"), (.02, 1.16, "gold"), (.055, 1.16, "gold"), (.065, 1.13, "gore"), (.08, 1.13, "gore")], .03, 1)
    with one(K):
        for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            with K.at(T(sx * .60, 1.42 + sy * .27, 1.13)):
                C.tooth(K, (0, 0), (-sx, -sy), .13)
        K.box((-.46, 1.46, 1.16), (.20, .50, .07), "iron", .02)
        K.box((-.46, 1.56, 1.20), (.10, .16, .03), "dark", .01)
        for x, y, f in ((.34, 1.62, (0, .2, 1)), (.46, 1.58, (.3, 0, 1)), (.40, 1.50, (-.2, -.2, 1)), (.28, 1.53, (0, 0, 1)), (.50, 1.69, (.2, .4, 1)), (.39, 1.70, (0, .5, 1))):
            C.skull(K, (x, y, 1.19), .14, f, "gold", up=(0, 1, 0))
        C.tendrils(K, (.36, 1.56, 1.135), .22, 6, .04, "flesh", 5, fork=False)
    with one(K), K.at(T(0, 1.77, 0), BACK):                          # rear face
        for s in (1, -1):
            K.box((s * .58, .48, .02), (.13, 1.04, .07), "iron", .02)
            C.studs(K, [(s * .58, .08 + i * .19, .055) for i in range(5)], .026)
            C.thorn(K, (s * .60, .93, .03), (0, .12, 1), .34, .055)
            C.thorn(K, (s * .40, .60, .03), (0, .02, 1), .30, .05)
        for x in (-.27, -.09, .09, .27):
            C.chain(K, [(x, 1.0, .02), (x, .05, .02)], .115, "rust" if abs(x) < .1 else "steel")
        C.skull(K, (0, .62, .07), .26, (0, 0, 1), "gold", up=(0, 1, 0))
    # twin exhaust tubes on the slope, right; grating, left
    M, w0, w1, H = quad((X0, Y1, Z0), (-X0, Y1, Z0), (X1, YB, Z1), (-X1, YB, Z1))
    with one(K), K.at(M):
        K.box((-1.02, H * .80, .09), (.20, .16, .14), "iron", .03)
        for x in (-1.12, -.92):
            K.tube([(-1.02 + (x + 1.02) * .4, H * .76, .10), (x, H * .55, .14), (x, H * .42, .14)], .045, "rust", 7, 6)
            K.cyl((x, H * .46, .14), (x, -.02, .12), .085, "iron", n=8)
            K.cyl((x, .02, .12), (x, -.06, .118), .06, "dark", n=8)
            for q in (.10, .22, .34):
                K.ring((x, H * q + .04, .13), .085, .018, "steel", (0, 1, 0), 8, 4)
        K.box((1.0, H * .66, .06), (.44, .22, .14), "rust", .03)
        for i in range(4):
            K.box((1.0, H * .66 - .07 + i * .045, .13), (.34, .02, .03), "dark", 0)


HEX = [(-.43, -.78), (.43, -.78), (.88, .19), (.43, .95), (-.43, .95), (-.88, .19)]


def body(K, tubes=False):
    """The turning part without weapons. tubes = missile pods will cover the flanks: nothing is spent on what they hide."""
    def ringof(k, z, d=0.0):
        return [(x * k, (y - .19) * k + .19, z) for x, y in HEX]
    K.loft([ringof(.88, 1.04), ringof(1.05, 1.10), ringof(1.06, 1.16), ringof(1.0, 1.49)], "iron")
    K.plate([Vector((x * 1.02, (y - .19) * 1.02 + .19)) for x, y in HEX], [(.03, 1.45, "gold"), (0, 1.47, "gold"), (0, 1.52, "gold"), (.015, 1.54, "gold"), (.05, 1.54, "gold"), (.06, 1.52, "gore"), (.08, 1.52, "gore")], .02, 1)
    lo, hi = [Vector(q) for q in ringof(1.06, 1.16)], [Vector(q) for q in ringof(1.0, 1.49)]
    for i in range(6):
        j = (i + 1) % 6
        a = lo[i].lerp(hi[i], .5)
        o = Vector((a.x, a.y - .19, 0)).normalized()
        K.tube([lo[i] + o * .0, hi[i]], .035, "iron", 6)
        C.studs(K, [lo[i].lerp(hi[i], q) + o * .035 for q in (.2, .5, .8)], .024, "steel", o)
        c = Vector((hi[i].x, hi[i].y, 1.52))
        C.tooth(K, (c.x - o.x * .05, c.y - o.y * .05), (-o.x, -o.y), .15, z=1.52)
        M, w0, w1, H = quad(lo[i], lo[j], hi[i], hi[j])
        with K.at(M):
            for q in ((-.6, -.2, .2, .6) if i in (1, 2, 4, 5) else (-.7, .7)):
                C.tooth(K, (q * w1, H - .02), (0, -1), .12)
            if i in (1, 2, 4, 5) and tubes:                  # one thorn at the free end of each flank
                q = {1: -.62, 2: .62, 4: -.62, 5: .62}[i]
                C.thorn(K, (q * w0, H * .40, .0), (0, .28, 1), .42, .052)
            elif i in (1, 2, 4, 5):
                for q in (-.62, 0, .62):
                    C.thorn(K, (q * w0, H * .40, .0), (0, .28, 1), .42, .052)
                K.box((.3 * w0, H * .72, .01), (.10, .14, .06), "rust", .015)
                if i in (2, 4):
                    C.festoon(K, (-w1 * .8, H * .82, .03), (w1 * .8, H * .82, .03), .10, .085, 2, .13, (0, 0, 1), (0, -1, 0))
                if i == 5:
                    C.skull(K, (.30 * w0, H * .52, .10), .27, (0, .1, 1), up=(0, 1, 0))
                if i == 1:
                    C.skull(K, (-.30 * w0, H * .56, .05), .17, (0, .1, 1), "gold", up=(0, 1, 0))
            elif i == 0:
                K.box((0, H * .45, .03), (.72, H * .9, .1), "dark", .02)
    for x in (-.16, .16):                                     # louvres before the cupola
        for q in range(4):
            K.box((x, -.55 - q * .045, 1.53), (.18, .022, .03), "dark", 0)
    # stowage bin on the rear
    K.box((0, 1.14, 1.41), (.98, .46, .26), "iron", .035)
    K.plate(rect(.92, .42, 0, 1.15), [(0, 1.52, "iron"), (0, 1.56, "iron"), (.04, 1.56, "iron"), (.05, 1.535, "dark"), (.07, 1.535, "dark")], .02, 1)
    K.box((.27, 1.20, 1.575), (.26, .15, .09), "rust", .02)
    for q in range(4):
        K.box((.17 + q * .065, 1.20, 1.625), (.03, .13, .02), "dark", 0)
    K.box((-.22, 1.06, 1.57), (.28, .11, .08), "gore", .02)
    K.cyl((-.31, 1.24, 1.53), (-.31, 1.24, 1.68), .058, "gold", r2=.05, n=8)
    K.cyl((-.31, 1.24, 1.67), (-.31, 1.24, 1.69), .035, "dark", n=6)
    K.tube([(-.25, 1.24, 1.57), (-.1, 1.26, 1.58), (.1, 1.22, 1.57)], .02, "steel", 6, 6)
    for s in (1, -1):
        C.skull(K, (s * .51, 1.12, 1.41), .19, (s, 0, 0), "gold")
    with K.at(T(0, 1.37, 1.41), BACK):
        for q in range(5):
            K.box((-.3 + q * .15, 0, .0), (.05, .16, .04), "dark", .01)


def cupola(K):
    """Stepped decagon with the star and a chain of golden skulls."""
    with K.at(T(0, .19, 1.52)):
        K.revolve([(.64, -.02), (.64, .05), (.56, .12), (.45, .135), (.44, .155, "iron"), (.37, .155, "iron"), (.355, .12, "dark"), (.01, .12, "dark")], "iron", 20)
        for M in radial(10, 18):
            with K.at(M):
                K.box((.585, 0, .075), (.09, .22, .10), "dark", .02, ry(38))
        for M in radial(8, 0):
            with K.at(M):
                C.skull(K, (.50, 0, .15), .135, (.35, 0, 1), "gold", up=(-1, 0, 0))
        n = 16
        for k in range(n):
            a, b = 2 * pi * k / n, 2 * pi * (k + 1) / n
            if k % 2 == 0:
                C.chain(K, [(.50 * cos(a + .13), .50 * sin(a + .13), .142), (.50 * cos(b + .26), .50 * sin(b + .26), .142)], .09)
        with K.at(T(0, 0, .12), rz(22.5 * 0)):
            for M in radial(8):
                with K.at(M):
                    K.prism([(.08, -.045), (.18, -.05), (.17, -.085), (.335, 0), (.17, .085), (.18, .05), (.08, .045)], 0, .035, "steel", .008)
            K.revolve([(.10, 0), (.10, .045), (.07, .055), (.01, .055)], "steel", 12)
        C.skull(K, (0, -.01, .19), .16, (0, -1, .8), "bone")
        for x in (-.10, .10):
            K.box((x, -.60, .03), (.09, .14, .07), "iron", .02)


def maw(K):
    """Golden daemon head round a muzzle at the origin, looking along -y (0.62 long)."""
    K.organic([("ball", (0, -.10, .02), (.125, .15, .20)), ("limb", [(0, -.05, .13), (0, -.30, .15), (0, -.57, .12)], [.115, .10, .072]),
               ("limb", [(0, -.05, -.13), (0, -.26, -.17), (0, -.44, -.15)], [.10, .085, .062]),
               ("limb", [(-.075, -.02, .17), (-.085, -.16, .20), (-.06, -.36, .19)], [.055, .05, .03]), ("limb", [(.075, -.02, .17), (.085, -.16, .20), (.06, -.36, .19)], [.055, .05, .03]),
               ("limb", [(-.10, .02, .06), (-.115, -.12, .0), (-.085, -.22, -.12)], [.055, .045, .035]), ("limb", [(.10, .02, .06), (.115, -.12, .0), (.085, -.22, -.12)], [.055, .045, .035]),
               ("ball", (-.045, -.58, .165), (.035, .05, .035)), ("ball", (.045, -.58, .165), (.035, .05, .035)),
               ("cut", (0, -.44, -.015), (.11, .28, .085))], "gold", voxel=.014, tris=900 if C.LOW else 1150, smooth=2, bumps=.010, bump_size=.07)
    for s in (1, -1):
        for q in range(3):                                   # snarling folds of the cheek
            K.tube([(s * .085, -.02 - q * .055, .10 - q * .02), (s * .150, -.05 - q * .055, .0), (s * .105, -.13 - q * .05, -.15)], [.012, .022, .010], "gold", 5, 5)
        for q in range(3):
            K.tube([(s * .02, -.34 - q * .07, .225 - q * .012), (s * .085, -.33 - q * .07, .19 - q * .01), (s * .10, -.30 - q * .07, .13)], [.012, .018, .010], "gold", 5, 4)
        K.ball((s * .10, -.215, .13), (.022, .035, .026), "red", 6, 4)
        C.hook(K, (s * .07, .02, .20), (s * .25, .9, .55), .20, .035, (0, 0, -.02), "gold", 1)
        for y, L in ((-.27, .07), (-.36, .065), (-.45, .06), (-.55, .085)):
            K.tube([(s * .052, y, .085), (s * .050, y - .01, .085 - L)], [.018, .003], "bone", 4, 1)
        for y, L in ((-.27, .06), (-.35, .06), (-.43, .08)):
            K.tube([(s * .045, y, -.125), (s * .045, y - .01, -.125 + L)], [.016, .003], "bone", 4, 1)
    K.cyl((0, .02, 0), (0, -.26, 0), .062, "dark", n=10)
    K.cyl((0, -.25, 0), (0, -.30, 0), .075, "steel", n=10)
    K.cyl((0, -.295, 0), (0, -.305, 0), .045, "dark", n=10, bevel=0)


def collar(K):
    """Mount plate the guns slide in (bone aim_vert_main). Pivot (0, -.72, 1.34)."""
    K.box((0, -.80, 1.32), (.34, .3, .28), "dark", .03)
    K.box((0, -.93, 1.34), (.84, .13, .50), "iron", .035)
    C.studs(K, [(x, -.995, z) for x in (-.36, .36) for z in (1.15, 1.34, 1.53)], .026, "steel", (0, -1, 0))
    for s in (1, -1):                                       # recoil slides, seen when the housing runs back
        K.cyl((s * .24, -.90, 1.20), (s * .24, -1.10, 1.20), .045, "steel", n=8)


def housing(K):
    """Gun housing: box with feed blocks and three spikes; it recoils (bone emplacement_gun_housing)."""
    K.box((0, -1.25, 1.27), (.70, .58, .34), "iron", .04)
    K.box((0, -1.05, 1.47), (.62, .22, .10), "dark", .02)
    for s in (1, -1):
        for q in range(6):                                   # belts
            K.box((s * .17, -1.03 - q * .058, 1.475), (.16, .04, .09), "steel" if q % 2 else "iron", .012)
        K.box((s * .17, -1.44, 1.49), (.20, .20, .13), "iron", .03)
        K.box((s * .17, -1.44, 1.56), (.12, .10, .02), "dark", 0)
        K.box((s * .355, -1.22, 1.26), (.05, .34, .16), "dark", .02)
        K.box((s * .37, -1.22, 1.26), (.05, .26, .07), "red", .01)
        C.studs(K, [(s * .35, y, z) for y in (-1.01, -1.49) for z in (1.15, 1.39)], .022, "steel", (s, 0, 0))
        C.thorn(K, (s * .36, -1.45, 1.36), (s, 0, .0), .47, .062)
        C.thorn(K, (s * .37, -1.02, 1.42), (s * .25, -1, .0), .0 + .52, .04)
    K.box((0, -1.25, 1.44), (.10, .5, .06), "gold", .02)
    C.thorn(K, (0, -1.22, 1.47), (0, 0, 1), .41, .058)
    with K.at(T(0, -1.545, 1.28), FRONT):
        K.revolve([(.05, -.02), (.05, .03), (.03, .04), (.005, .04)], "gold", 8)


def gun(K):
    """Housing with the twin daemon barrels, all of it recoiling; collar(K) goes on the pitch bone."""
    housing(K)
    for x in (-.17, .17):
        K.cyl((x, -1.48, 1.26), (x, -1.76, 1.26), .115, "dark", n=14)
        for q in range(3):
            K.ring((x, -1.57 - q * .055, 1.26), .115, .02, "iron", (0, 1, 0), 9 if C.LOW else 12, 3 if C.LOW else 4)
        with K.at(T(x, -1.72, 1.26)):
            maw(K)


def pods(K):
    """Missile tubes on both flanks (bone missletubes, which recoils); the trunnion goes on aim_vert_missle."""
    for s in (1, -1):
        with K.at(scale(s, 1, 1)):
            pod(K, s)


def trunnion(K):
    """Pitch axle of the pods (bone aim_vert_missle)."""
    for s in (1, -1):
        K.cyl((s * .60, .18, 1.34), (s * .80, .18, 1.34), .16, "dark", n=8)
        K.cyl((s * .70, .18, 1.34), (s * .765, .18, 1.34), .22, "iron", n=8)


def pod(K, s):
    XI, XO, ZT = .77, 1.30, 1.635
    def sec(y, zb, d=0.0):                                    # section at y, bottom at zb
        return [(XI + d, y, zb + d), (XI + d, y, ZT - d), (1.15 - d * .4, y, ZT - d), (XO - d, y, 1.50 - d * .4), (XO - d, y, max(zb + .10, 1.18) + d * .4), (1.22 - d * .4, y, zb + d)]
    K.loft([sec(-.68, 1.19, .02), sec(-.66, 1.17), sec(-.56, 1.065), sec(.60, 1.065), sec(.84, 1.31), sec(.86, 1.33, .02)], "gore")
    # gold: broad band over the rear, frame round the outer face, bottom edge, front corner
    def strap(y0, y1, z0, h=.032, mat="gold", z1=None):       # plate bent over top and flank
        P = [(XI + .02, ZT), (1.15, ZT), (XO, 1.50), (XO, z0)] if z1 is None else [(XI + .02, ZT), (1.15, ZT), (XO, 1.50), (XO, z0), (1.22, z1)]
        L = []
        for k, (x, z) in enumerate(P):
            o = [(0, 1), (.4, .92), (.92, .4), (1, 0), (.7, -.7)][k]
            a, b = Vector((x, 0, z)), Vector((x + o[0] * h, 0, z + o[1] * h))
            L.append([(a.x - o[0] * .03, y0, a.z - o[1] * .03), (b.x, y0, b.z), (b.x, y1, b.z), (a.x - o[0] * .03, y1, a.z - o[1] * .03)])
        K.loft(L, mat)
    strap(.72, .875, 1.32, .038)
    with K.at(T(XO, 0, 0), SIDE):                             # outer face, x = world y, y = z
        K.sweep([(.80, 1.36, 0), (.80, 1.33, 0), (.585, 1.115, 0), (-.53, 1.115, 0), (-.625, 1.20, 0), (-.625, 1.50, 0)], [(-.05, -.04), (.05, -.04), (.05, .025), (.025, .045), (-.025, .045), (-.05, .025)], "gold")
        for y, z in ((.79, 1.46), (.70, 1.24), (.52, 1.115), (.24, 1.115), (-.30, 1.115), (-.62, 1.26), (-.62, 1.44)):
            C.studs(K, [(y, z, .038)], .02, "dark")
        C.tooth(K, (.55, 1.15), (0, 1), .13)
        C.tooth(K, (-.59, 1.40), (1, 0), .12)
        C.skull(K, (-.42, 1.31, .05), .25, (0, 0, 1), "gold", up=(0, 1, 0))
        K.box((.38, 1.33, .01), (.30, .22, .05), "iron", .012)
        for q in range(4):
            K.box((.38, 1.265 + q * .042, .036), (.24, .018, .025), "dark", 0)
    # chains bound round the middle
    for q in range(3):
        y = -.01 + q * .075
        C.chain(K, [(XI + .03, y, ZT + .02), (1.15, y + .02, ZT + .025), (XO + .02, y - .01, 1.50), (XO + .03, y + .01, 1.09)], .118, "rust" if q == 1 else "steel")
    for y in (-.075, .215):                                   # rails that hold the chains
        strap(y - .018, y + .018, 1.09, .03, "iron", z1=1.05)
    # roof: raised plates, louvre, missile clamp, spine
    K.box((.96, .46, ZT + .012), (.24, .32, .05), "iron", .012)
    for q in range(5):
        K.box((.96, .36 + q * .05, ZT + .042), (.18, .022, .03), "dark", 0)
    K.box((.93, -.28, ZT + .01), (.20, .22, .045), "slate", .012)
    K.tube([(1.08, -.13, ZT + .012), (1.08, -.40, ZT + .015), (1.02, -.50, ZT + .02)], .018, "rust", 6, 5)
    K.box((.98, -.55, ZT + .045), (.26, .12, .09), "dark", .035)
    for x in (.91, 1.05):
        K.box((x, -.55, ZT + .09), (.05, .15, .05), "iron", 0)
    K.box((1.02, -.665, 1.35), (.44, .05, .40), "iron", .035)
    K.prism([(1.17, -.67), (1.30, -.67), (1.30, -.56), (1.22, -.56)], 1.50, ZT + .02, "gold", .0)
    C.studs(K, [(x, .80, ZT + .036) for x in (.86, 1.0, 1.12)], .02, "dark")
    # the tube: octagon with a ribbed jacket, open at both ends
    with K.at(T(1.02, 0, 1.345), rx(90)):                     # local z = -y
        w = 22.5
        K.revolve([(.115, .52, "dark"), (.150, .80, "dark"), (.155, .965, "dark"), (.175, 1.0, "steel"), (.205, .985, "slate"), (.205, .91, "slate"), (.185, .89, "iron"), (.185, .66, "iron")], "iron", 8, start=w, caps=False)
        K.cyl((0, 0, .55), (0, 0, .74), .125, "red", r2=.03, n=8)
        for M in radial(8, 0):
            with K.at(M):
                K.box((.174, 0, .80), (.03, .05, .18), "slate", 0)
        K.revolve([(.19, -.70, "iron"), (.19, -.90, "iron"), (.205, -.91, "slate"), (.205, -.965, "slate"), (.17, -.975, "steel"), (.15, -.965, "dark"), (.13, -.75, "dark"), (.01, -.74, "dark")], "iron", 8, start=w)
