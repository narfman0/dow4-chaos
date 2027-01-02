"""Chaos sacrificial circle: crater of flesh-rock with the eight-arrowed floor, spear palisade, brass-plank scaffold with impaled remains."""
from common_chaos_pit import *
import common_chaos_pit as CP
from staged import *

K = SKit("chaos", "bld_circle")
C.LOW = True
materials(K, 2.0, .84, star=.9)
pit_materials(K, 1.7, .80, 1.20)
fires(K)
count = watch(K, globals())
wholes("skull chain torso plank lance fence spear", globals(), vars(C), vars(CP))
FOOT = [(-.05, 3.49), (1.69, 3.35), (2.92, 1.72), (3.25, .05), (2.88, -1.65), (1.69, -2.83), (-.03, -3.42), (-1.45, -2.98), (-2.77, -1.87), (-3.31, .05), (-3.04, 1.72), (-1.71, 2.96)]
LIP = [(2.46 * cos(radians(30 * k)), 2.46 * sin(radians(30 * k))) for k in range(12)]


def ground():
    mound(K, FOOT, LIP, [(0, .03, .0), (.16, .12, .4), (.32, .27, .7), (.48, .44, .9), (.62, .62, 1), (.76, .82, .9), (.88, 1.04, .7), (.95, 1.20, .4), (1.0, 1.28, .2)],
          [(.955, 1.33), (.90, 1.30), (.865, 1.14), (.84, .92), (.82, .70), (.80, .52)], z0=-.06, n=150, seed=9, amp=.13, u=.62)
    rng = random.Random(8)
    for k in range(18):                                       # torn edge
        a, q = rng.uniform(0, 2 * pi), rng.uniform(.06, .13)
        K.ball((2.24 * cos(a), 2.24 * sin(a), 1.27), (q, q * 1.4, q * .8), "mound", 7, 4, rot=rz(degrees(a)))
    for p, d, L, r, s in (((-1.9, -2.55, .24), (.9, -.5, 0), .8, .045, 1), ((1.1, -2.75, .34), (.6, -1, -.3), .5, .04, 2), ((2.75, 1.45, .2), (-.6, 1, 0), .8, .045, 3), ((-.62, -2.78, .40), (.05, -1, -.3), .5, .04, 5), ((-2.75, .95, .3), (-.3, 1, -.1), .6, .04, 6)):
        guts(K, Vector(p) + Vector((0, 0, .015)), d, L, r, s)
    for p, f in (((1.42, 2.95, .34), (.3, .9, .3)), ((2.45, 1.85, .42), (.8, .3, .4))):
        C.skull(K, p, .20, f)
    for a, b in (((1.62, 2.85, .30), (1.42, 3.12, .22)), ((1.2, 3.0, .27), (1.36, 2.72, .42))):
        K.tube([a, Vector(a).lerp(Vector(b), .5), b], [.035, .02, .035], "husk", 6, 4)
    with K.at(T(2.50, 1.62, .52), rz(130), rx(-35), scale(.62)):
        torso(K, ((-.40, -.05, .1), None), tris=700)


def floor():
    R = 1.92                                                 # the octagon has its corners on the axes
    O = lambda r: [Vector(v) for v in ngon(8, r, 0)]
    K.plate(O(R + .10), [(0, .40, "gold"), (0, .72, "gold"), (.025, .75, "gold"), (.075, .75, "gold"), (.095, .70, "slate"), (.10, .73, "slate"), (.22, .80, "slate"), (.27, .80, "slate"), (.33, .66, "dark"), (.36, .66, "dark")], .02, 1)
    for M in radial(8, 22.5):
        with K.at(M):
            r = R * cos(radians(22.5))
            for y in (-.48, -.16, .16, .48):                  # thorns along the golden edge
                C.thorn(K, (r + .02, y, .74), (.05, 0, 1), .36, .034, "gold", "dark", 5)
            for y in (-.32, .32):
                K.box((r - .14, y, .80), (.13, .11, .05), "dark", .015)
            K.box((r - .14, 0, .80), (.10, .26, .05), "iron", .015)
            C.studs(K, [(r - .14, y, .81) for y in (-.56, .56)], .024)
        with K.at(M):                                        # eight floor plates with open seams
            q = 1.46
            K.prism([(.02, -.0), (q, -q * math.tan(radians(22.5)) + .02), (q, q * math.tan(radians(22.5)) - .02)], .62, .685, "slate", .012)
    K.revolve([(.88, .66), (.88, .715), (.865, .73), (.80, .73), (.785, .70), (.785, .66)], "gold", 32, caps=False)
    K.revolve([(.782, .652, "dark"), (.782, .69, "dark"), (.74, .70, "slate"), (.02, .715, "slate")], "slate", 32)
    for M in radial(8, 0):
        with K.at(M):
            K.box((.55, 0, .708), (.40, .022, .02), "dark", 0)
    signs(K, .69, .84, 1.44, .52, .44, .705, 22.5, ridge=.045, h=.055)


def palisade():
    z = 1.52
    for a, b in (((-1.94, 1.45), (-.96, 2.15)), ((-.72, 2.32), (.49, 2.41)), ((.78, 2.24), (1.74, 1.62)), ((1.84, 1.49), (2.27, .37)), ((2.29, .0), (1.94, -1.08)), ((1.87, -1.21), (1.21, -1.93)),
                 ((1.08, -2.0), (.10, -2.40)), ((-.10, -2.38), (-1.13, -2.02)), ((-1.22, -1.93), (-2.00, -1.21)), ((-2.06, -1.08), (-2.30, -.02)), ((-2.34, .13), (-2.03, 1.22))):
        fence(K, (*a, z), (*b, z), 3, .52, .08, .095, .024, .24, .42)


def hang(K, p, drop, link=.11, skull=True):
    """Chain hanging from p with a small skull at its end."""
    p = Vector(p)
    C.chain(K, [p, p - Vector((0, 0, drop))], link, "blackiron", .19)
    if skull:
        C.skull(K, p - Vector((0, 0, drop + .06)), .20, (-.6 if p.x > 0 else .6, -.8, 0), "oldbone")


def scaffold():
    pl = lambda a, b, w=.15, d=.09, cut=.0, **k: plank(K, a, b, w, d, cut=cut, **k)
    # posts
    pl((-2.48, .78, .30), (-2.57, .90, 2.20), .17, .10, .08, up=(0, 1, 0))
    pl((-1.84, -2.24, .22), (-2.24, -2.30, 2.38), .17, .10, .08, up=(1, 0, 0))
    pl((-1.63, -2.34, .24), (-1.76, -2.41, 2.10), .18, .10, .10, up=(1, 0, 0))
    pl((.18, -3.10, .05), (.21, -3.48, 3.08), .17, .11, .0, up=(1, 0, 0))
    pl((2.63, -1.41, .22), (2.87, -1.36, 2.06), .17, .10, .06, up=(0, 1, 0))
    pl((3.00, 1.07, .10), (3.01, 1.00, 2.24), .17, .10, .06, up=(0, 1, 0))
    # rails between them
    pl((-2.66, 1.02, 2.12), (-2.22, -2.62, 1.98), .14, .07, up=(0, 0, 1))
    pl((-2.62, .92, 1.54), (-2.60, -1.25, .47), .15, .07, up=(0, 0, 1))
    pl((-2.42, -2.08, 1.68), (.74, -3.30, 1.39), .15, .07, up=(0, 0, 1))
    pl((.10, -3.10, .84), (2.98, -1.32, 1.46), .15, .07, up=(0, 0, 1))
    pl((2.90, 1.98, 1.97), (2.92, .3, 2.06), .13, .07, up=(0, 0, 1)); pl((2.92, .4, 2.05), (2.82, -1.66, 1.98), .13, .07, up=(0, 0, 1))
    lance(K, (2.90, 1.9, 1.96), (2.88, 2.32, 1.92), .022, .24)
    lance(K, (2.80, -1.4, 1.40), (3.16, -1.16, 1.50), .022, .22)
    # iron straps where planks cross
    for p, a in (((-2.57, .88, 2.05), 0), ((-2.56, .86, 1.50), 0), ((-2.16, -2.30, 1.95), 0), ((-1.75, -2.40, 1.60), 0), ((.20, -3.30, 1.42), 0), ((.19, -3.14, .90), 0), ((2.80, -1.38, 1.42), 0), ((2.86, -1.36, 1.98), 0), ((3.0, 1.0, 2.02), 0), ((.21, -3.44, 2.80), 0)):
        K.box(p, (.22, .22, .055), "dark", .015, rz(a))
        C.studs(K, [Vector(p) + Vector((x, y, 0)) for x, y in ((.11, 0), (-.11, 0))], .025, "steel", (0, -1, .2))
    # the cross at the front with two bodies
    pl((-.74, -3.38, 2.84), (1.10, -3.40, 2.76), .14, .09, up=(0, 0, 1))
    lance(K, (1.05, -3.40, 2.76), (1.32, -3.40, 2.75), .022, .22); lance(K, (-.7, -3.38, 2.84), (-1.0, -3.37, 2.855), .022, .22)
    lance(K, (.21, -3.48, 3.0), (.24, -3.57, 3.51), .024, .24)
    with K.at(T(.21, -3.24, 2.52), rz(180), scale(.78)):
        torso(K, ((-.66, .16, .36), (.62, .16, .36)), tilt=-15)
    with K.at(T(.78, -3.30, 2.02), rz(150), scale(.68)):
        torso(K, ((-.24, .0, -.42), (.24, .0, -.42)), tilt=15, legs=True)
    C.chain(K, [(.78, -3.38, 2.76), (.78, -3.32, 2.30)], .11, "blackiron", .19)
    for x, dr in ((-.60, 1.0), (-.38, .55), (-.12, .75), (.44, .62), (.98, .42)):
        hang(K, (x, -3.39, 2.76), dr, .11, skull=False)
    C.chain(K, [(-.38, -3.39, 2.74), (-.2, -3.36, 2.1), (.1, -3.33, 1.95), (.44, -3.36, 2.15), (.6, -3.39, 2.74)], .11, "blackiron", .19)
    # impaled ones on the posts
    lance(K, (-2.56, .92, 2.05), (-2.62, .96, 2.76), .024, .22)
    with K.at(T(-2.58, .86, 2.42), rz(-75), scale(.66)):
        torso(K, ((-.32, -.05, -.2), None), tilt=10, tris=800)
    lance(K, (-1.76, -2.42, 2.0), (-1.76, -2.56, 3.21), .026, .26)
    with K.at(T(-1.76, -2.50, 2.28), rz(-20), rx(6), scale(.72)):
        torso(K, ((-.70, -.10, .30), (.30, -.12, -.24)), tilt=-15, tris=900)
    lance(K, (-2.24, -2.30, 2.25), (-2.33, -2.32, 2.80), .024, .22)
    lance(K, (2.88, -1.36, 1.95), (2.98, -1.32, 2.80), .024, .24)
    with K.at(T(2.92, -1.38, 2.32), rz(-30), scale(.70)):
        torso(K, (None, (.32, -.06, -.20)), tilt=-10, tris=800)
    lance(K, (3.01, 1.0, 2.1), (3.04, .94, 2.70), .024, .24)
    with K.at(T(2.96, .94, 2.42), rz(-60), scale(.62)):
        torso(K, ((-.28, -.06, -.26), (.30, -.04, -.22)), tilt=15, tris=800)
    # chains on the rails
    W = lambda y: -2.66 + (1.02 - y) / 3.64 * .44             # beam on the left
    hang(K, (W(.35), .35, 2.05), .34); hang(K, (W(-.28), -.28, 2.02), .36, skull=False); hang(K, (W(-.56), -.56, 2.01), .95, skull=False); hang(K, (W(-1.65), -1.65, 1.97), .62)
    hang(K, (-1.05, -2.62, 1.50), .55); hang(K, (1.62, -2.18, 1.10), .45, skull=False)
    # high beam between the back posts: the wide loop and the skull on its own chain inside it
    C.chain(K, [(2.87, -.20, 1.99), (2.87, -.22, 1.72), (2.87, -.33, 1.42), (2.86, -.58, 1.24), (2.85, -.84, 1.42), (2.84, -.95, 1.72), (2.84, -.97, 1.98)], .105, "blackiron", .20)
    for y in (-.20, -.70, -.97):
        K.ring((2.86, y, 2.015), .10, .022, "blackiron", (0, 1, 0), 8, 4)   # rings round the beam
    hang(K, (2.86, -.70, 1.97), .34, .10)
    # one more hauls itself over the edge
    with K.at(T(.48, 2.02, 1.42), rz(-15), rx(-40), scale(.60)):
        torso(K, ((-.62, -.28, .16), (.40, -.20, .0)), rag=False, tilt=-15, tris=800)


wholes("hang", globals())
with pieces(K, "mound", .0, .26, sink=3.2, dur=.26):
    ground()
with pieces(K, "floor", .24, .42, sectors(8, rs=(1.0,)), sink=3.2, dur=.06, order=lambda c, p: (-c[1], c[2])):
    floor()
with pieces(K, "fence", .42, .64, sectors(12), out=.6, up=1.6, dur=.05, order=lambda c, p: c[2]):
    palisade()
with pieces(K, "frame", .62, .95, sectors(10, (1.3, 2.3)), out=1.0, up=1.8, dur=.05):
    scaffold()
rift(K, "well", (0, 0, .58), 1.42, up=.115, clip="study", secs=6)
show_tally(K, count)
finish(K, tris=(2000, 45000))
