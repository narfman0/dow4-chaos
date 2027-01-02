"""Chaos plasma generator: four armoured legs with golden blades round the reactor socket, ribbed ducts running into the ground."""
from common_chaos_power import *
import common_chaos_power as CP
from staged import *

K = SKit("chaos", "bld_generator")
C.LOW = True
materials(K, 1.15, 1.0)
duct_mats(K, 1.0)
fires(K, k=2.2)
count = watch(K, globals())
wholes("skull duct blade thorn", globals(), vars(C), vars(CP))
STREAM = (1.96, 3.2)                                          # how far the stream is lifted, its length


def core(K, c, z, r, up, q, secs=6):
    """The heart that shows while something is studied: a ball of fire that lies inside the plinth at rest (r, centre z), is lifted by `up` between the claws and swells
    to q times its size and back; a thin stream from the socket to the bowl goes through it, sparks turn round it."""
    K.part("core", (*c, z))
    K.key("study", "core", *[(secs * i / 4, dict(move=(0, 0, up), size=q * k)) for i, k in enumerate((.72, 1, .72, 1, .72))])
    with K.on("core"), K.at(T(*c, z)):
        K.ball((0, 0, 0), (r, r, r * 1.12), "rift", 12, 8)
    K.part("stream", (*c, z))
    H = STREAM
    K.key("study", "stream", *[(secs * i / 4, dict(move=(0, 0, H[0]), size=(k, k, H[1] / .2))) for i, k in enumerate((.6, 1.15, .6, 1.15, .6))])
    with K.on("stream"), K.at(T(*c, z)):
        K.revolve([(.15, -.1), (.07, -.04), (.07, .04), (.15, .1)], "glow", 6)
    K.part("sparks", (*c, z))
    K.key("study", "sparks", *[(secs * i / 8, dict(move=(0, 0, up + .10 * (i % 2)), size=q * (.98 if i % 2 else .90), turn=45 * i)) for i in range(9)])
    with K.on("sparks"), K.at(T(*c, z)):
        for M in radial(4, 20):
            with K.at(M, T(r * 1.22, 0, 0), rx(35)):
                K.revolve([(.004, -r * .42), (r * .11, 0), (.004, r * .42)], "glow", 4)
    K.aside.update(("core", "stream", "sparks"))



def claw(k, t0, tilt, depth, foot, close):
    """One leg comes up out of the ground leaning outwards and closes round the core."""
    n = f"leg{k}"
    K.part(n, foot)
    lean = dict(turn=tilt, axis=(0, 1, 0))
    K.key("build", n, (0, dict(move=(0, 0, -depth), **lean)), (t0 * BT, dict(move=(0, 0, -depth), **lean)), ((t0 + .16) * BT, lean), (close * BT, lean), ((close + .07) * BT, dict(axis=(0, 1, 0))))
    return n


def leg(k):
    with K.on(claw(k, .10 + .04 * [0, 2, 3, 1][k], 20, 7.6, (1.5, 0, 0), .40)):
        frame_()
    t = .56 + .02 * k
    with put(K, f"spine{k}", t, t + .05, move=(1.6, 0, .5)):
        spine()
    t = .76 + .025 * k
    with put(K, f"blade{k}", t, t + .05, move=(.9, 0, 2.2)):
        horn()


def frame_():
    w = .20
    with K.at(UP):
        K.prism([(1.0, .1), (1.74, .1), (1.80, 2.3), (1.50, 4.35), (1.42, 4.9), (1.02, 5.38), (.22, 5.38), (.22, 5.02), (.70, 4.96), (1.0, 4.50)], -w, w, "iron", 0)
        K.prism([(1.05, -.04), (1.96, -.04), (2.04, .50), (2.03, 1.2), (1.93, 2.22), (1.80, 2.34), (1.34, 2.06), (1.22, 1.52), (1.05, 1.46)], -.30, .30, "iron", .05)
        K.prism([(1.66, 4.26), (1.70, 4.52), (1.62, 4.88), (1.10, 5.52), (.62, 5.52), (.62, 5.34), (1.0, 5.22), (1.30, 4.80), (1.36, 4.26)], -.275, .275, "iron", .045)
        K.box((.98, 2.95, 0), (.10, 2.9, .30), "dark", 0)       # ladder of ribs on the inner edge
        for i in range(9):
            K.box((.92, 1.70 + i * .30, 0), (.07, .13, .26), "slate", 0)
    def flat(s):
        # gold line up the inner edge and round the arch
        jag(K, [(1.09, 1.58), (1.09, 2.30), (1.17, 2.52), (1.11, 2.74), (1.11, 4.34), (1.02, 4.72), (.80, 4.98)], ((0, .5), (3, .12), (3, .48), (3, .84), (4, .5)), z=0, side=1, size=.19, w=.12)
        for i in range(3):
            K.box((1.36, 3.86 + i * .13, .0), (.17, .07, .06), "dark", 0)
        K.box((1.45, 2.95, .0), (.16, .62, .05), "slate", 0)
        C.studs(K, [(1.30, 3.3, .0), (1.50, 2.52, .0)], .035)
    mirror_sides(K, w, flat)
    def low(s):                                                # lower block: trimmed dark panel with the big bolt
        K.prism([(1.10, .10), (1.62, .10), (1.62, 1.28), (1.10, 1.28)], -.02, .035, "dark", 0)
        jag(K, [(1.09, 1.36), (1.66, 1.36), (1.72, 1.98)], ((0, .3), (0, .75)), z=0, side=1, size=.16, w=.12)
        with K.at(T(1.36, .86, .03)):
            K.revolve([(.19, -.02), (.19, .05), (.15, .08), (.11, .08), (.10, .04, "dark"), (.005, .04, "dark")], "slate", 8, start=22.5)
            K.box((0, 0, .06), (.15, .045, .05), "steel", 0)
        for i in range(3):
            K.box((1.88, .52 + i * .14, .0), (.17, .07, .06), "dark", 0)
        C.studs(K, [(1.80, .2, 0), (1.84, 1.75, 0), (1.55, 1.75, 0)], .035)
    mirror_sides(K, .30, low)
    def up(s):
        C.studs(K, [(1.46, 4.42, 0), (1.42, 4.92, 0), (1.06, 5.38, 0)], .04)
        K.box((1.50, 4.66, 0), (.16, .26, .04), "rust", 0)
    mirror_sides(K, .275, up)


def spine():
    """Dark field between golden rails, six thorns; skull and plates of the lower block."""
    a, b = Vector((1.815, 0, 2.30)), Vector((1.545, 0, 4.30))
    with K.at(aim(a, b, (1, 0, 0))):                           # local y outwards, z up the leg
        L = (b - a).length
        K.box((0, -.01, L / 2), (.30, .10, L), "dark", 0)
        for s in (1, -1):
            K.box((s * .185, .0, L / 2), (.075, .17, L), "gold", .0)
        K.box((0, .0, .02), (.42, .17, .09), "gold", 0); K.box((0, .0, L - .04), (.42, .17, .09), "gold", 0)
        for i in range(6):
            C.thorn(K, (0, .03, .17 + i * .315), (0, 1, .12), .24, .055, "gold", "slate", 5)
        for i in range(5):
            K.box((0, .035, .33 + i * .315), (.22, .03, .045), "slate", 0)
    C.skull(K, (2.04, 0, .92), .32, (1, 0, .05), "gold")
    K.box((2.02, 0, .40), (.06, .34, .34), "slate", .015)
    for i in range(3):
        K.box((2.045, 0, .30 + i * .10), (.05, .24, .045), "dark", 0)
    K.box((1.99, 0, 1.70), (.08, .36, .60), "slate", .02, ry(-6))


def horn():
    """Blade in its black clamp."""
    blade(K, (1.98, 4.80), (1.10, 6.84), .60, .40, .08)
    with K.at(T(0, 0, 0)):
        for s in (1, -1):
            with K.at(T(1.56, s * .115, 5.06), ry(-24)):
                K.loft([[(-.24, 0, -.10), (.10, 0, -.17), (.10, 0, .17), (-.24, 0, .10)], [(-.24, s * .07, -.08), (.12, s * .13, -.12), (.12, s * .13, .12), (-.24, s * .07, .08)]], "dark")
                C.studs(K, [(0, s * .11, 0)], .06, "steel", (0, s, 0))


def crown():
    """Crossed beams, hanging bowl, gold tile with the skull."""
    for M in radial(4, 45):
        with K.at(M):
            K.box((.42, 0, 5.18), (.62, .34, .30), "dark", .03)
            for x in (.34, .56):
                K.box((x, 0, 5.18), (.11, .42, .38), "iron", .025)
            K.box((.45, 0, 5.36), (.36, .16, .06), "slate", 0)
    with K.at(rz(45)):
        K.box((0, 0, 5.24), (.58, .58, .40), "iron", .05)
        K.plate(rect(.56, .56), [(0, 5.40, "gold"), (0, 5.50, "gold"), (.03, 5.53, "gold"), (.09, 5.53, "gold"), (.10, 5.47, "dark"), (.12, 5.47, "dark")], .02, 1)
    K.ball((0, .02, 5.50), (.15, .17, .13), "gold", 10, 6)      # skull lying on its back
    K.box((0, -.15, 5.53), (.18, .15, .10), "gold", .0)
    for x in (-1, 1):
        K.ball((x * .062, -.06, 5.615), (.042, .045, .025), "dark", 7, 4)
    K.revolve([(.50, 5.05, "dark"), (.60, 4.98, "dark"), (.60, 4.84), (.52, 4.72), (.44, 4.46), (.30, 4.42), (.28, 4.36, "dark"), (.20, 4.36, "dark"), (.19, 4.40, "warp"), (.01, 4.42, "warp")], "duct", 8, start=22.5)
    for M in radial(4, 45):
        with K.at(M):
            K.box((.54, 0, 4.62), (.10, .16, .34), "rust", .02, ry(12))
    K.box((.0, -.02, 4.18), (.17, .17, .50), "duct", .03)
    K.box((.0, -.02, 3.95), (.21, .21, .10), "dark", .02)


def base():
    """Sloping plinth between the legs, golden jagged foot, stars; socket of the reactor."""
    B = [(-1.22, -1.22), (1.22, -1.22), (1.22, 1.22), (-1.22, 1.22)]
    U = [(x * .64, y * .64) for x, y in B]
    K.loft([[(x, y, -.08) for x, y in B], [(x, y, .10) for x, y in B], [(x, y, .96) for x, y in U], [(x * .93, y * .93, 1.03) for x, y in U]], "iron")
    F = [quad((*B[i], .10), (*B[(i + 1) % 4], .10), (*U[i], .96), (*U[(i + 1) % 4], .96)) for i in range(4)]
    for i, (M, w0, w1, H) in enumerate(F):
        with K.at(M):
            K.box((0, H - .04, .01), (1.5, .08, .07), "duct", 0)
            if i == 3:
                continue                                       # the duct box
            K.sweep([(-.98, .05, .0), (.98, .05, .0)], [(-.09, -.03), (.09, -.03), (.09, .05), (0, .075), (-.09, .05)], "gold")
            for x, q in ((-.82, .22), (-.52, .15), (-.22, .24), (.12, .17), (.42, .24), (.76, .18)):
                C.tooth(K, (x, .12), (0, 1), q, z=.0)
            K.prism([(-.46, .20), (.46, .20), (.34, H - .12), (-.34, H - .12)], -.02, .05, "slate", 0)
            with K.at(T(0, H * .52, .05)):
                K.revolve([(.29, -.03), (.29, .05), (.265, .075), (.235, .075), (.225, .045, "dark"), (.01, .045, "dark")], "gold", 8, start=22.5)
                with K.at(T(0, 0, .045)):
                    for M8 in radial(8):
                        with K.at(M8):
                            K.prism([(.05, -.018), (.13, -.022), (.12, -.055), (.22, 0), (.12, .055), (.13, .022), (.05, .018)], 0, .05, "gold", 0)
                    K.revolve([(.07, 0), (.05, .07), (.005, .08)], "gold", 8)
            for s in (1, -1):
                K.box((s * .56, H * .5, .0), (.045, H * .75, .06), "dark", 0, rz(s * 15))
                C.studs(K, [(s * .42, .28, .05), (s * .31, H - .2, .05)], .03)
    K.revolve([(.62, 1.0), (.62, 1.24), (.58, 1.29), (.49, 1.29), (.46, 1.24, "dark"), (.44, 1.10, "dark"), (.38, 1.09, "dark"), (.36, 1.13, "slate"), (.20, 1.15, "slate"), (.18, 1.12, "dark"), (.01, 1.12, "dark")], "duct", 8, start=22.5)
    for M in radial(8, 0):
        with K.at(M):
            K.box((.585, 0, 1.12), (.05, .20, .10), "dark", 0)


def ducts():
    with K.at(T(-1.12, 0, .66)):
        K.box((0, 0, 0), (.66, .92, .66), "slate", .05)
        K.box((-.33, 0, .0), (.07, .82, .56), "gold", .02)
        K.box((-.36, 0, .0), (.06, .72, .46), "dark", 0)
        C.studs(K, [(x, y, .33) for x in (-.24, .2) for y in (-.38, .38)], .035)
    for y0, y1, z0, x1 in ((-.33, -.46, .72, -2.40), (-.11, -.18, .84, -2.55), (.11, .16, .84, -2.52), (.33, .50, .72, -2.45), (-.22, -.36, .52, -2.12)):
        duct(K, [(-1.42, y0, z0), (-1.78, y0 * 1.05, z0 + .10), (-2.10, (y0 + y1) / 2, z0 * .74), (x1, y1, .04)], .135, pitch=1.5)
        K.ring((-1.50, y0, z0 + .02), .145, .03, "gold", (1, 0, -.2), 7, 3)
    for a, b, h in (((-3.72, 2.60), (-2.97, 1.60), .23), ((-4.50, .95), (-3.18, .26), .30), ((-4.22, -.32), (-2.80, -.18), .30), ((-5.74, -2.48), (-4.70, -1.78), .24)):
        a, b = Vector((*a, -.05)), Vector((*b, -.05))
        d = (b - a).normalized() * .10
        z = Vector((0, 0, h))
        duct(K, [a - d * .2 - Vector((0, 0, .22)), a.lerp(b, .30) + z, a.lerp(b, .66) + z * .92, b + d * .2 - Vector((0, 0, .22))], .155, pitch=1.3)


LIGHTS(K, "lamp", .95)
with pieces(K, "plinth", 0, .12, sink=1.6, dur=.12):
    base()
for k, M in enumerate(radial(4, 45)):
    with K.at(M):
        leg(k)
with lamps(K, "lamp"), pieces(K, "crown", .48, .60, lambda c: (c.z > 5.0, int(degrees(atan2(c.y, c.x)) // 90) if c.length > 0 and c.x ** 2 + c.y ** 2 > .05 and c.z > 5.0 else 9), out=.0, up=2.4, dur=.05, order=lambda c, p: (c[0], c[1])):
    crown()
with pieces(K, "duct", .66, .80, lambda c: int((c.x + 7) * 3) * 100 + int((c.y + 5) * 4), sink=1.9, dur=.05, order=lambda c, p: -p.x):
    ducts()
core(K, (0, 0), .55, .34, 2.15, 2.25)
show_tally(K, count)
finish(K, tris=(2000, 15000))
