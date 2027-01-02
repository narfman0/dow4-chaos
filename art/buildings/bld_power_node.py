"""Chaos power node: four kneed legs with white spikes and golden blades round a hanging bowl, reactor socket, two duct boxes."""
from common_chaos_power import *
import common_chaos_power as CP
from staged import *

K = SKit("chaos", "bld_power_node")
C.LOW = True
materials(K, 1.25, .86)
cool(K, .9, .92)
duct_mats(K, 1.0)
K.mat("duct", (106, 103, 92), low=(70, 67, 58), high=(164, 160, 144), rough=.6, scale=1.8, extra=lambda n, l, c: nodes_mix(n, l, c, (70, 65, 54), 2.4, .52, .62, .6, 10, .6, .7))
K.mat("bead", (176, 112, 62), low=(96, 50, 30), high=(230, 176, 110), rough=.4, scale=2.4)
K.mat("leather", (104, 72, 60), low=(62, 38, 32), high=(164, 126, 106), rough=.55, scale=1.8)
fires(K, k=2.2)
count = watch(K, globals())
wholes("skull duct blade thorn", globals(), vars(C), vars(CP))
STREAM = (2.06, 2.95)                                         # how far the stream is lifted, its length
C0 = (-.055, -.03)


def core(K, c, z, r, up, q, secs=6):
    """The heart that shows while something is studied: a ball of fire that lies inside the plinth at rest (r, centre z), is lifted by `up` between the claws and swells
    to q times its size and back; a thin stream from the socket to the bowl goes through it, sparks turn round it."""
    K.part("core", (*c, z))
    K.key("study", "core", *[(secs * i / 4, dict(move=(0, 0, up), size=q * k)) for i, k in enumerate((.72, 1, .72, 1, .72))])
    with K.on("core"), K.at(T(*c, z)):
        K.ball((0, 0, 0), (r, r, r * 1.12), "rift", 9, 5)
    K.part("stream", (*c, z))
    H = STREAM
    K.key("study", "stream", *[(secs * i / 4, dict(move=(0, 0, H[0]), size=(k, k, H[1] / .2))) for i, k in enumerate((.6, 1.15, .6, 1.15, .6))])
    with K.on("stream"), K.at(T(*c, z)):
        K.revolve([(.15, -.1), (.07, -.04), (.07, .04), (.15, .1)], "glow", 5)
    K.part("sparks", (*c, z))
    K.key("study", "sparks", *[(secs * i / 8, dict(move=(0, 0, up + .10 * (i % 2)), size=q * (.98 if i % 2 else .90), turn=45 * i)) for i in range(9)])
    with K.on("sparks"), K.at(T(*c, z)):
        for M in radial(3, 20):
            with K.at(M, T(r * 1.12, 0, 0), rx(35)):
                K.revolve([(.004, -r * .42), (r * .11, 0), (.004, r * .42)], "glow", 4)
    K.aside.update(("core", "stream", "sparks"))

def bead(K, p, r, d=(0, 0, 1), n=4):
    with K.at(T(*p), aim((0, 0, 0), d)):
        K.revolve([(r, -r * .1), (r * .02, r * .75)], "bead", n)


def minor(K, p):
    """Small skull on the outer face, looking along +x."""
    with K.at(T(*p)):
        K.ball((0, 0, .03), (.075, .115, .115), "bone", 6, 4)
        K.box((.035, 0, -.085), (.075, .11, .07), "bone", 0)
        for s in (1, -1):
            K.box((.066, s * .042, .02), (.03, .045, .05), "dark", 0)


def claw(k, t0, tilt, depth, foot, close):
    """One leg comes up out of the ground leaning outwards and closes round the core."""
    n = f"leg{k}"
    K.part(n, foot)
    lean = dict(turn=tilt, axis=(0, 1, 0))
    K.key("build", n, (0, dict(move=(0, 0, -depth), **lean)), (t0 * BT, dict(move=(0, 0, -depth), **lean)), ((t0 + .16) * BT, lean), (close * BT, lean), ((close + .07) * BT, dict(axis=(0, 1, 0))))
    return n


def leg(k, front):
    with K.on(claw(k, .10 + .04 * [0, 2, 3, 1][k], 20, 7.0, (1.8, 0, 0), .40)):
        frame_(front)
    t = .68 + .02 * k
    with put(K, f"spikes{k}", t, t + .05, move=(1.4, 0, .9)):
        spikes()
    t = .80 + .025 * k
    with put(K, f"blade{k}", t, t + .05, move=(.9, 0, 2.2)):
        horn()


def frame_(front):
    """front: which flat side (+1/-1) looks towards the duct boxes; the foot spike sits on the other one."""
    w = .22
    with K.at(UP):
        K.prism([(.50, 5.44), (1.42, 5.44), (2.74, 3.50), (2.76, 1.05), (2.42, .35), (1.36, .35), (1.34, 1.0), (1.72, 1.58), (1.80, 2.0), (1.78, 3.32), (1.06, 4.84), (.50, 4.84)], -w, w, "slate", .02)
        K.prism([(1.08, -.12), (2.32, -.12), (2.56, .22), (2.44, .58), (1.72, 1.0), (1.14, 1.04), (1.08, .9)], -.35, .35, "olive", .05)
        for i in range(3):                                      # claws under the foot
            K.box((1.30 + i * .42, -.13, 0), (.20, .10, .62), "slate", 0)
        K.prism([(1.66, 5.18), (1.74, 5.24), (2.84, 3.66), (2.84, 3.48), (2.70, 3.48)], -.16, .16, "hide", .02)      # dark spine of the slope
        K.box((1.66, 2.65, 0), (.16, 1.2, .26), "dark", 0)     # stepped inner edge
        for i in range(4):
            K.box((1.60, 2.25 + i * .28, 0), (.08, .15, .24), "olive", 0)
        for r in (.62, 1.42):                                    # golden hoops of the shoulder
            K.box((r, 5.14, 0), (.10, .70, .52), "gold", 0)
        K.box((1.02, 5.47, 0), (.62, .08, .26), "iron", .02)

    def flat(s):
        jag(K, [(.68, 4.92), (1.18, 4.92), (2.20, 3.34), (2.20, 2.06), (1.94, 1.84), (1.78, 1.80), (1.80, 1.50), (1.40, 1.02)], ((0, .5), (1, .25), (1, .72), (2, .12), (2, .62), (3, .4)), side=1, size=.17, w=.10)
        jag(K, [(1.50, 5.06), (2.66, 3.40)], ((0, .35), (0, .7)), side=-1, size=.12, w=.07)
        for x in (.88, 1.12):
            K.box((x, 5.20, 0), (.15, .17, .05), "dark", 0)
        for d, m in ((0, "ash"), (.15, "gored")):                # chains wound round the slope
            for i in range(5):
                r = 1.50 + i * .24 + d * .5
                K.box((r, 4.18 - d + (.012 if i % 2 else -.012) - i * .012, .0), (.26, .045, .06) if i % 2 else (.18, .08, .04), m, 0)
        K.box((2.62, 1.64, 0), (.30, .74, .07), "gold", 0)     # bracket
        for i in range(3):
            K.box((2.68, 1.44 + i * .20, .03), (.20, .07, .04), "dark", 0)
        for i in range(6):                                       # chain with a bunch of beads
            K.box((1.98, 2.02 - i * .10, .02), (.045 if i % 2 else .085, .10, .05), "ash", 0)
        for x, y in ((1.92, 1.40), (2.06, 1.38), (1.98, 1.28), (2.10, 1.22), (1.90, 1.24), (2.0, 1.12)):
            bead(K, (x, y, .02), .085)
        K.box((2.40, 2.6, 0), (.05, .9, .03), "dark", 0)
    mirror_sides(K, w, flat)

    def low(s):
        K.prism([(1.20, .06), (2.24, .06), (2.38, .28), (2.30, .50), (1.68, .86), (1.20, .90)], -.02, .03, "iron", 0)
        if s != front:
            K.ring((1.62, .52, .05), .17, .05, "leather", (0, 0, 1), 7, 4)
            C.thorn(K, (1.62, .52, .02), (.0, -.16, 1), .92, .12, "steel", "leather", 6)
    mirror_sides(K, .35, low)


def spikes():
    """Skulls, bracket and the four white spikes of the outer face."""
    K.box((2.76, 0, 3.42), (.12, .54, .13), "gold", 0)
    for i in range(4):
        minor(K, (2.79, 0, 3.10 - i * .275))
    K.box((2.75, 0, 1.64), (.11, .54, .74), "gold", 0)
    for i in range(3):
        K.box((2.80, 0, 1.44 + i * .20), (.05, .36, .08), "dark", 0)
    for y, z in ((-.08, .96), (.08, .96), (0, .78)):
        bead(K, (2.70 - (.98 - z) * .5, y, z), .11, (1, 0, -.4))
    a, b = Vector((1.70, 0, 5.24)), Vector((2.80, 0, 3.66))     # four white spikes up the slope
    n = Vector((1.58, 0, 1.10)).normalized()
    for i, u in enumerate((.02, .30, .59, .89)):
        p = a.lerp(b, u)
        K.box(tuple(p), (.30, .30, .07), "iron", 0, ry(90 - degrees(atan2(n.z, n.x))))
        C.thorn(K, p, n, .74, .13, "steel", "dark", 4)


def horn():
    blade(K, (1.44, 5.54), (.79, 7.20), .42, .32, .055)
    for s in (1, -1):
        with K.at(T(1.20, s * .08, 5.66), ry(-21)):
            K.loft([[(-.20, 0, -.10), (.08, 0, -.16), (.08, 0, .16), (-.20, 0, .10)], [(-.18, s * .06, -.07), (.10, s * .11, -.10), (.10, s * .11, .10), (-.18, s * .06, .07)]], "dark")


def crown():
    K.revolve([(.40, 4.80), (.80, 4.80), (.80, 5.08), (.74, 5.14), (.70, 5.36), (.58, 5.42), (.47, 5.42), (.45, 5.34, "gold"), (.40, 5.34, "gold"), (.39, 5.28, "dark"), (.01, 5.28, "dark")], "slate", 12)
    for M in radial(8, 0):
        with K.at(M):
            K.box((.62, 0, 5.40), (.20, .05, .06), "dark", 0)
    for M in radial(8, 0):                                      # golden star with the central spike
        with K.at(M, T(0, 0, 5.28)):
            K.prism([(.08, -.06), (.24, -.085), (.40, 0), (.24, .085), (.08, .06)], 0, .06, "gold", 0)
    K.revolve([(.15, 5.28, "gold"), (.13, 5.38, "gold"), (.09, 5.42), (.004, 6.11)], "steel", 6)
    for M in radial(4, 0):
        with K.at(M):
            K.box((.66, 0, 4.86), (.34, .86, .32), "olive", .05)
            K.box((.70, 0, 5.05), (.22, .60, .10), "iron", 0)
            K.box((.84, 0, 4.86), (.04, .62, .14), "dark", 0)
    K.plate(rect(1.40, 1.40), [(.12, 4.52, "dark"), (0, 4.56, "olive"), (0, 4.68, "olive"), (.12, 4.76, "olive")], .22, 1)
    K.revolve([(.20, 3.84, "dark"), (.52, 3.84), (.62, 3.92), (.72, 4.10), (.76, 4.38), (.72, 4.56)], "slate", 8, start=22.5)
    for M in radial(4, 0):
        with K.at(M):
            K.box((.69, 0, 4.26), (.07, .40, .42), "olive", 0, ry(12))
            C.skull(K, (.71, 0, 4.28), .30, (1, 0, .0), "gold")
            for s in (1, -1):
                K.box((.68, s * .29, 4.24), (.05, .06, .40), "iron", 0, ry(12))
        with K.at(M, rz(45)):
            K.box((.68, 0, 4.24), (.06, .30, .34), "dark", 0, ry(14))


def socket():
    K.revolve([(.40, .36), (.54, .40), (.58, .50), (.62, .96), (.60, 1.05), (.50, 1.05), (.48, .99, "dark"), (.46, .80, "dark"), (.01, .78, "dark")], "leather", 10)
    for M in radial(6, 0):
        with K.at(M):
            K.box((.60, 0, .72), (.08, .32, .34), "leather", 0, ry(5))
        with K.at(M, rz(30)):
            K.box((.60, 0, .74), (.05, .10, .52), "dark", 0, ry(5))
    K.revolve([(.30, .0, "dark"), (.44, .0, "dark"), (.44, .40, "dark"), (.30, .40, "dark")], "dark", 6)


def feeds():
    for s in (1, -1):                                          # two feed lines from the right-hand legs
        duct(K, [(1.12, s * .98, 1.05), (1.06, s * .86, 1.62), (.82, s * .52, 1.60), (.52, s * .26, .98)], .13, "duct", 6, 2.7, False)
        K.box((1.10, s * 1.0, 1.05), (.36, .36, .26), "slate", .04, rz(45))


def ductbox():
    """Box between the legs with the bead field and four ducts (drawn on the front side)."""
    with one(K):
        K.loft([[(x * a, y0, z) for x, y0 in ((-1, q0), (1, q0), (1, q1), (-1, q1))] for a, z, q0, q1 in ((1.16, -.06, -2.06, -.98), (1.16, .14, -2.06, -.98), (.93, .74, -1.80, -1.02), (.88, .80, -1.76, -1.06))], "olive")
        with K.at(T(0, -1.41, .80)):
            for x, y, a, b in ((0, -.31, 1.72, .07), (0, .31, 1.72, .07), (-.83, 0, .07, .62), (.83, 0, .07, .62)):
                K.box((x, y, .015), (a, b, .08), "slate", 0)
            rng = random.Random(3)
            for j in range(4):
                for i in range(11):
                    bead(K, (-.72 + i * .138 + (j % 2) * .06, -.21 + j * .14, .02), rng.uniform(.088, .108), (rng.uniform(-.2, .2), rng.uniform(-.2, .2), 1))
        for x in (-1.0, 1.0):
            K.box((x, -1.95, .30), (.10, .10, .36), "iron", 0, rx(24))
    for x0, x1, y1 in ((-.78, -.90, -3.02), (-.28, -.24, -3.30), (.20, .24, -3.12), (.66, .84, -3.04)):
        with one(K):
            K.box((x0, -1.90, .56), (.36, .16, .34), "slate", 0, rx(-20))
            K.box((x0, -1.95, .74), (.30, .06, .05), "gold", 0)
            duct(K, [(x0, -1.84, .56), (x0 * 1.02, -2.28, .72), (x1 * .98, -2.78, .46), (x1, y1, -.20)], .125, "duct", 6, 2.7, False)


def loose():
    for a, b in (((-.96, 5.12), (-.56, 3.86)), ((1.20, 4.92), (.70, 3.86)), ((-.92, -5.18), (-.56, -3.90)), ((1.20, -4.92), (.72, -3.90))):
        a, b = Vector((*a, -.05)), Vector((*b, -.05))
        z = Vector((0, 0, .26))
        duct(K, [a - Vector((0, 0, .20)), a.lerp(b, .30) + z, a.lerp(b, .66) + z * .92, b - Vector((0, 0, .20))], .14, "duct", 6, 2.4, False)


with K.at(T(*C0, 0)):
    with pieces(K, "socket", 0, .12, sink=1.6, dur=.12):
        socket()
    for k, M in enumerate(radial(4, 45)):
        with K.at(M):
            leg(k, 1 if k % 2 else -1)
    with pieces(K, "crown", .48, .60, lambda c: sum(c.z > z for z in (4.50, 5.27)), out=0, up=2.4, dur=.06, order=lambda c, p: -c):
        crown()
    with pieces(K, "box", .58, .76, lambda c: (c.y > 0, c.y ** 2 > 3.1 and int((c.x + 3) * 2.6)), sink=2.0, dur=.06, order=lambda c, p: (c[1] is not False, -p.y)):
        for M in (Matrix(), rz(180)):
            with K.at(M):
                ductbox()
    with pieces(K, "feed", .74, .79, sectors(4), out=.4, up=1.2, dur=.04):
        feeds()
    core(K, (0, 0), .39, .33, 2.05, 3.0)
with pieces(K, "loose", .74, .84, lambda c: (c.y > 0, c.x > 0), sink=1.5, dur=.05):
    loose()
show_tally(K, count)
finish(K, tris=(2000, 15000))
