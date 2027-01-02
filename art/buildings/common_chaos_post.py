"""Shared by the three listening posts: crate (tier 1), armoured core slab, ring, guns, ammunition (tier 2/3), skirt (tier 3)."""
import common_chaos as C
from common_chaos import *
from common_chaos_turret import apart, ember, steps, wedge
from staged import one

ZF, ZN, ZR = 1.49, 2.84, 3.10                                 # crate: foot, nose, roof
YB, YF, YN, YR = .65, -.47, -.82, -.58                        # rear wall, foot, nose, front edge of the roof
WF, WN, WR = .77, .94, .93                                    # half widths there


def body_half(K, xi):
    """Dark inner body from x = xi outwards (xi < 0: the whole crate)."""
    def sec(z, w, y, d=0.0):
        a = -w if xi < 0 else xi
        return [(a, y + d, z), (w - d, y + d, z), (w - d, YB - d, z), (a, YB - d, z)]
    K.loft([sec(ZF, WF, YF, .03), sec(ZF + .05, WF + .006, YF - .013), sec(ZN, WN, YN), sec(ZR, WR, YR)], "hide")


def blister(K, tris=1.0):
    """Dark ribbed eye in a golden octagon, local xy plane, z outwards, tooth along -x (towards the front)."""
    n = 18
    K.revolve([(.455, -.03), (.455, .045), (.43, .08), (.385, .08), (.365, .03), (.365, -.03)], "gold", 8, start=22.5, caps=False)
    C.tooth(K, (-.41, 0), (-1, 0), .20, z=.0)
    C.studs(K, [(.405 * cos(radians(45 * k)), .405 * sin(radians(45 * k)), .08) for k in range(8)], .02, "dark")
    K.revolve([(.335, 0, "flesh"), (.33, .05, "flesh"), (.345, .10, "dark"), (.32, .19, "dark"), (.25, .30, "dark"), (.17, .39, "dark"), (.10, .42, "dark"), (.01, .425, "dark")], "dark", n)
    for k in range(n):                                       # flutes that run out into claws, every third one bare bone
        with K.at(rz(360 / n * k)):
            L = (1, .8, .9)[k % 3]
            m = ("bone", "flesh", "rust")[k % 3]
            K.tube([(.315, 0, .03), (.348, 0, .10), (.348 - .035 * L, 0, .10 + .10 * L), (.348 - .115 * L, 0, .10 + .21 * L)], [.034, .036, .026, .004], m, 5, 6, flat=1.35)


def flank(K, s, xi=.5, low=True):
    """One side of the crate: collar, inclined front slab, blister, plates."""
    with K.at(scale(s, 1, 1)):
        M, w0, w1, H = quad((WF, YF, ZF), (WF, YB, ZF), (WN, YN, ZN), (WN, YB, ZN))
        # slab that follows the leaning front edge
        a0, a1 = Vector((WF, YF, ZF)), Vector((WN, YN, ZN))
        def strip(da, db, h0, h1, mat, b0=0.0):
            L = []
            for t in (0, 1):
                p = a0.lerp(a1, t)
                L.append([(p.x - .03, p.y + da, p.z), (p.x + h1, p.y + da + .012, p.z), (p.x + h1, p.y + db - .012, p.z), (p.x - .03, p.y + db, p.z)])
            K.loft(L, mat)
        with one(K):
            strip(-.02, .19, 0, .05, "iron")
            for t in (.10, .32, .54):                             # hatches in the slab
                p = a0.lerp(a1, t)
                K.box((p.x + .055, p.y + .105, p.z), (.03, .09, .13), "dark", .008)
            if low:
                K.box((WF + .02, .09, ZF + .035), (.09, 1.12, .09), "slate", .02)
            # wall relief: raised rune plates on the dark wall
            with K.at(M):
                for x, y, a, b in ((.40, .16, .16, .22), (.40, .42, .10, .10), (.02, .20, .20, .16), (.02, .37, .14, .06), (-.24, .14, .14, .05), (.42, .95, .10, .30), (.42, 1.22, .16, .10), (-.42, 1.18, .10, .16)):
                    K.box((x, y, .012), (a, b, .05), "dark", .012)
                    K.box((x, y, .036), (a * .55, b * .45, .02), "slate", 0)
                K.box((.505, H * .5, .015), (.07, H * .96, .06), "slate", .015)
                C.studs(K, [(.505, .12 + .2 * i, .045) for i in range(6)], .02)
        with one(K):
            # collar under the roof
            K.loft([[(WN - .04, y, ZN - .04) for y in (YR - .02, YB + .02)] + [(WN + .045, y, ZN - .02) for y in (YB + .02, YR - .02)],
                    [(WR - .06, y, ZR + .01) for y in (YR - .02, YB + .02)] + [(WR + .035, y, ZR + .01) for y in (YB + .02, YR - .02)]], "iron")
            with K.at(T(WN + .04, 0, 0), SIDE):
                K.box((YB - .045, (ZN + ZR) / 2 - .01, .01), (.15, ZR - ZN + .08, .06), "gold", .02)
                C.studs(K, [(YB - .045, ZN + .03, .04), (YB - .045, ZR - .07, .04)], .022, "dark")
                K.box((-.02, ZR - .03, .0), (1.2, .07, .05), "gold", .015)
        with one(K), K.at(T(WN - .06, .06, 2.465), ry(-7), SIDE):
            blister(K)


def side_spikes(K, s, skull=False):
    """Three great spikes from the collar, the front one through a skull on the right hand side of the gunner (x < 0)."""
    with K.at(scale(s, 1, 1)):
        with one(K):
            for y in (.44, -.10):
                C.thorn(K, (WR + .02, y, 2.97), (.86, 0, .53), .60, .086, n=8)
        with one(K):
            C.thorn(K, (WR + .02, -.50, 2.97), (.86, 0, .53), .60, .086, n=8)
            if skull:
                with K.at(T(1.075, -.50, 3.015), rz(38), rx(0)):
                    K.skull((0, 0, 0), .34, "bone", "dark", (.35, -1, -.12))
                for d in (-.05, .05):
                    K.tube([(1.10 + d, -.62, 2.90), (1.12 + d * 1.6, -.63, 2.80), (1.10 + d * 2, -.60, 2.70)], [.03, .026, .005], "flesh", 6, 5)


def roof_half(K, a, b, whole):
    """Plate and front chamfer from x = a to b."""
    K.prism([(a + .01, YR), (b - .01, YR), (b - .01, YB), (a + .01, YB)], ZR - .06, ZR + .015, "iron", .01)
    ra, rb = [(x * WN / WR if abs(x) == WR else x) for x in (a, b)]
    M, w0, w1, H = quad((ra, YN, ZN), (rb, YN, ZN), (a, YR, ZR), (b, YR, ZR))
    with K.at(M):
        C.panel(K, [(-w0, -.02), (w0, -.02), (w1, H + .02), (-w1, H + .02)], .085, .06, "iron", r=.02, sink=.012)
        for s in (1, -1):
            if whole or (s > 0) == (a > 0):
                with K.at(T(s * (w1 - .075), H - .06, .015), rz(-135 if s > 0 else -45)):
                    C.tooth(K, (0, 0), (1, 0), .16)


def roof_frame(K, xi=None):
    """Roof plate and front chamfer with thick gold borders; xi = inner edge when only a flank shows."""
    if xi is None:
        with one(K):
            roof_half(K, -WR, WR, True)
            seams(K, [(-WR + .01, WR - .01)])
        with one(K), K.at(T(0, 0, ZR)):
            C.trim(K, [(-WR + .05, YR + .04), (WR - .05, YR + .04), (WR - .05, YB - .05), (-WR + .05, YB - .05)], .115, .075)
            for sx in (1, -1):
                for y, sy in ((YR + .08, 1), (YB - .09, -1)):
                    C.tooth(K, (sx * (WR - .09), y), (-sx, sy), .20, z=.015)
                    C.studs(K, [(sx * (WR - .14), y + sy * .05, .07)], .025, "dark")
        return
    for s in (1, -1):
        with one(K):
            a, b = (xi, WR) if s > 0 else (-WR, -xi)
            roof_half(K, a, b, False)
            seams(K, [(.56, WR - .01) if s > 0 else (-WR + .01, -.56)])
            with K.at(scale(s, 1, 1), T(0, 0, ZR)):
                C.trim(K, [(xi - .02, YR + .04), (WR - .05, YR + .04), (WR - .05, YB - .05), (xi - .02, YB - .05)], .10, .075, closed=False)
                C.tooth(K, (WR - .09, YR + .08), (-1, 1), .17, z=.015)
                C.tooth(K, (WR - .09, YB - .09), (-1, -1), .17, z=.015)


def chimney(K):
    """Stub flue in its well on the roof, right rear."""
    K.plate([(.58, .38), (.86, .05), (.86, .40)][::1], [(0, ZR - .01, "slate"), (0, ZR + .05, "slate"), (.03, ZR + .05, "slate"), (.035, ZR + .018, "dark"), (.05, ZR + .018, "dark")], .02, 1)
    K.box((.745, .27, ZR + .13), (.12, .12, .27), "slate", .02, taper=.72)
    K.box((.745, .27, ZR + .265), (.05, .05, .02), "dark", 0)


def louvre(K, w, h, n, z=.0, slat="smeared", ang=24):
    """Vent with a frame and n leaning blades, local xy plane, growing along +z."""
    K.plate(rect(w, h), [(0, z - .03, "iron"), (0, z + .045, "iron"), (.012, z + .055, "iron"), (.04, z + .055, "iron"), (.045, z + .006, "dark"), (.06, z + .006, "dark")], .012, 1)
    for i in range(n):
        K.box((0, -h / 2 + .055 + (h - .11) * (i + .5) / n, z + .028), (w - .085, (h - .11) / n * .66, .02), slat, 0, rx(ang))


def pack(K, top=3.31, bottom=1.94, y0=-.44, low=False):
    """Eight-sided machine pack: lies over the roof (tier 1) and hangs behind the rear wall."""
    with one(K):
        P = lambda y: [(-.46, y + .13), (-.33, y), (.33, y), (.46, y + .13), (.46, 1.30), (.33, 1.43), (-.33, 1.43), (-.46, 1.30)]
        if y0 < .6:                                              # part over the roof
            K.prism([(-.455, y0 + .14), (-.32, y0 + .01), (.32, y0 + .01), (.455, y0 + .14), (.455, .75), (-.455, .75)], ZR - .05, top - .03, "iron", .0)
        Q = [(-.455, .55), (.455, .55), (.455, 1.295), (.325, 1.42), (-.325, 1.42), (-.455, 1.295)]
        K.prism(Q, bottom, top - .03, "iron", .0)
        O = P(y0)
        K.plate([Vector(p) for p in O], [(.02, top - .13, "gold"), (-.015, top - .115, "gold"), (-.015, top - .015, "gold"), (.01, top + .012, "gold"), (.065, top + .012, "gold"), (.08, top - .02, "slate"), (.10, top - .02, "slate"), (.13, top - .008, "slate"), (.15, top - .008, "iron")], .02, 1)
        # gold foot of the pack
        K.sweep([(.462, .60, bottom + .035), (.462, 1.30, bottom + .035), (.33, 1.43, bottom + .035), (-.33, 1.43, bottom + .035), (-.462, 1.30, bottom + .035), (-.462, .60, bottom + .035)], [(-.03, -.05), (.03, -.05), (.03, .04), (-.01, .055), (-.03, .055)], "gold")
        for x, y, d in ((.475, .30, (1, 0)), (-.475, .30, (-1, 0)), (.475, .98, (1, 0)), (-.475, .98, (-1, 0))):
            with K.at(T(x * .985, y, top - .12), rz(90 * d[0]), rx(90)):
                C.tooth(K, (0, .01), (0, -1), .13)
    with one(K), K.at(T(0, 1.425, 0), BACK):                 # rear face
        for x in (-.21, .21):
            C.tooth(K, (x, top - .11), (0, -1), .13)
        with K.at(T(0, (bottom + top) / 2 - .05, 0)):
            louvre(K, .52, top - bottom - .36, 12)
        K.box((-.40, bottom + .7, -.055), (.05, .9, .05), "slate", 0)
    with one(K):
        for s in (1, -1):                                        # flanks behind the wall
            with K.at(scale(s, 1, 1), T(.455, 0, 0), SIDE):
                K.box((.97, bottom + .62, .0), (.40, .86, .05), "slate", .015)
                K.box((.97, bottom + .80, .022), (.28, .34, .03), "dark", .01)
                C.studs(K, [(.97 + a, bottom + .62 + b, .025) for a in (-.17, .17) for b in (-.38, .0, .38)], .02)
                if s < 0:
                    for i in range(6):
                        K.box((.72, bottom + .42 + i * .11, .01), (.05, .06, .03), "red" if i % 2 else "star", 0)
                K.tube([(.76, bottom + .16, .02), (.92, bottom + .14, .03), (1.20, bottom + .16, .03), (1.22, bottom + .5, .01)], .024, "rust", 6, 9)
    if low:                                                  # tier 2: tapered shaft under the pack with a heap of skulls
        with one(K):
            K.loft([[(x, y, z) for x, y in ((-.36, .8), (.36, .8), (.36, yy), (-.36, yy))] for z, yy in ((.62, .98), (.75, 1.12), (bottom + .02, 1.36))], "dark")
            M, w0, w1, H = quad((.36, 1.12, .75), (-.36, 1.12, .75), (.36, 1.36, bottom), (-.36, 1.36, bottom))
            with K.at(M):
                for s in (1, -1):
                    K.box((s * .32, H * .5, .02), (.10, H, .09), "gold" if s < 0 else "slate", .02)
                for i in range(7):
                    K.box((0, .52 + i * .095, .012), (.5, .05, .04), "slate", 0, rx(25))
                for i, (x, y) in enumerate(((-.14, .10), (.03, .06), (.18, .12), (-.06, .24), (.11, .26), (-.16, .34), (.02, .38))):
                    C.skull(K, (x, y, .07), .19, (.2 * sin(i * 2), .1, 1), "gold", up=(.2, 1, 0))


def top_vent(K, top=3.31):
    with K.at(T(0, .95, top - .008)):
        louvre(K, .54, .70, 12)


def front(K):
    """Tier 1 front wall: leaning plate with a dark gate, two latches, golden skull, round lock with the red eye."""
    M, w0, w1, H = quad((-WF, YF, ZF), (WF, YF, ZF), (-WN, YN, ZN), (WN, YN, ZN))
    gate = [(.44, 0), (.575, .86), (.43, 1.03), (-.43, 1.03), (-.575, .86), (-.44, 0)]
    with one(K), K.at(M):
        K.prism([(-w0, 0), (-.44, 0), (-.575, .86), (-.43, 1.03), (.43, 1.03), (.575, .86), (.44, 0), (w0, 0), (w1, H), (-w1, H)], -.02, .075, "iron", .0)
        with K.at(T(0, 0, .055)):                              # thick grey lip round the gate
            K.sweep([(x, y, 0) for x, y in gate], [(-.045, -.05), (.035, -.05), (.035, .03), (.01, .055), (-.025, .055), (-.045, .02)], "slate")
        C.trim(K, [(-.47, .045), (-w0 + .05, .045), (-w1 + .055, H - .055), (w1 - .055, H - .055), (w0 - .05, .045), (.47, .045)], .115, .075, closed=False, z=.07)
        for s in (1, -1):
            C.tooth(K, (s * (w0 - .09), .09), (-s, 1), .20, z=.07)
            C.studs(K, [(s * (w0 - .135), .135, .125)], .025, "dark")
            C.studs(K, [(s * (w0 + (w1 - w0) * t - .05), H * t, .145) for t in (.25, .5, .75)], .024, "dark")
    with one(K), K.at(M):
        for s in (1, -1):
            K.box((s * .305, .945, .06), (.31, .13, .22), "slate", .025)
            K.box((s * .305, .945, .17), (.25, .075, .02), "steel", .008)
            C.studs(K, [(s * .305 - .08, .945, .18), (s * .305 + .08, .945, .18)], .022, "dark")
            K.tube([(s * .42, .84, .03), (s * .47, .64, .035), (s * .41, .46, .03), (s * .40, .12, .02)], .022, "rust", 6, 9)
            K.box((s * .29, .42, .01), (.16, .36, .05), "dark", .012)
            K.box((s * .29, .42, .035), (.08, .24, .02), "slate", 0)
            K.box((s * .28, .11, .01), (.20, .10, .05), "dark", .012)
        K.skull((0, .77, .04), .30, "gold", "dark", (0, 0, 1))
        with K.at(T(0, .385, 0), scale(1.08)):
            K.revolve([(.185, -.02), (.185, .10), (.165, .125), (.135, .125), (.125, .08, "dark"), (.10, .08, "dark"), (.095, .11, "steel"), (.07, .125, "steel"), (.06, .09, "dark"), (.002, .09, "dark")], "slate", 8, start=22.5)
            K.ball((0, 0, .10), (.045, .045, .03), "red", 10, 6)
            C.studs(K, [(.16 * cos(radians(45 * k)), .16 * sin(radians(45 * k)), .12) for k in range(8)], .016)
    M, w0, w1, H = quad((-WN, YN, ZN), (WN, YN, ZN), (-WR, YR, ZR), (WR, YR, ZR))
    with one(K), K.at(M):
        for x in (-.44, 0, .44):
            K.box((x, H * .5, .02), (.13, .13, .05), "slate", .015)
            C.thorn(K, (x, H * .5, .045), (0, -.68, .72), .30, .05, n=8)


def seams(K, xs):
    """Golden rolls over the two bends of the front."""
    for a, b in xs:
        for y, z, w in ((YN - .01, ZN, WN / WR), (YR - .005, ZR + .005, 1)):
            K.tube([(a * w, y, z), (b * w, y, z)], .052, "gold", 6)


def rear_wall(K):
    K.box((0, YB + .005, ZF + .05), (1.56, .05, .11), "slate", .02)
    for s in (1, -1):
        with K.at(scale(s, 1, 1), T(.70, YB - .01, 0), BACK, scale(1, 1, 1)):
            K.box((0, 3.07, .02), (.46, .10, .05), "gold", .015)
            K.box((0, 2.35, .01), (.24, .62, .05), "dark", .02)
            K.box((0, 2.35, .035), (.12, .44, .03), "slate", .01)


def crate_body(K):
    with one(K):
        body_half(K, -1)
        K.box((0, .13, ZF - .0), (1.40, .95, .06), "dark", .0)


def crate(K):
    """Tier 1: the whole box, plate by plate round crate_body()."""
    with one(K):
        rear_wall(K)
    for s in (1, -1):
        flank(K, s)
    front(K)
    roof_frame(K)
    for s in (1, -1):
        with one(K), K.at(T(s * .70, .02, ZR + .015)):         # roof relief beside the pack
            K.box((0, -.22, .0), (.24, .40, .04), "iron", .015)
            if s < 0:
                for i in range(5):
                    K.box((0, .16 + i * .06, .005), (.22, .026, .04), "dark", 0)
            K.tube([(s * .10, -.44, .02), (s * .12, 0, .025), (s * .10, .42, .02)], .02, "steel", 6, 4)
            if s > 0:
                with K.at(T(-s * .70, -.02, -ZR - .015)):
                    chimney(K)
    pack(K)
    with one(K):
        top_vent(K)
        K.box((0, .06, 3.302), (.50, .74, .035), "iron", .015)  # raised plate in front of the vent
        C.studs(K, [(x, y, 3.32) for x in (-.21, .21) for y in (-.27, .06, .39)], .022)
    for s in (1, -1):
        side_spikes(K, s, s < 0)


# ---- tiers 2 and 3 ----------------------------------------------------------------------------------------------------
CX = .60                                                      # half width of the core
CORE = [(-.50, .50), (.95, .50), (1.05, .62), (1.03, 1.40), (1.16, 1.57), (1.15, 3.34), (.95, 3.45), (-.66, 3.45), (-.98, 3.04), (-.98, 2.92), (-.60, 1.40), (-.60, .66)]
LOWLESS = [(.95, 1.9), (1.16, 1.9), (1.15, 3.34), (.95, 3.45), (-.66, 3.45), (-.98, 3.04), (-.98, 2.92), (-.73, 1.9)]


def core_body(K, low=True):
    """The slab itself."""
    with one(K), K.at(SIDE):
        K.prism(CORE if low else LOWLESS, -CX + .03, CX - .03, "hide", 0)


def core(K, low=True):
    """Upright armoured slab between the two half crates, gold all round the edge of both cheeks."""
    poly = CORE if low else LOWLESS
    with K.at(SIDE):
        for s in (1, -1):
            with one(K), K.at(scale(1, 1, s), T(0, 0, CX - .03)):
                n = len(poly)
                c = Vector((sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n))
                pts = [Vector(p) for p in poly]
                if low:
                    path, closed = pts, True
                else:
                    path, closed = pts[1:], False
                K.sweep([(p.x, p.y, 0) for p in (path if s > 0 else path)], [(-.02, -.10), (.13, -.10), (.13, .035), (.10, .065), (.02, .065), (-.02, .03)][::1] if _ccw(pts) < 0 else
                        [(.02, .03), (-.02, .065), (-.10, .065), (-.13, .035), (-.13, -.10), (.02, -.10)], "gold", closed)
                for p, d in (((1.05, 3.30), (-1, -.8)), ((-.89, 2.96), (1, -.2))):
                    C.tooth(K, p, d, .20, z=.02)
                if low:
                    for p, d in (((.93, .66), (-1, 1)), ((-.47, .66), (1, 1)), ((.22, .62), (0, 1))):
                        C.tooth(K, p, d, .24, z=.02)
                    for x in (-.18, .38):                     # brass-less runes above the plinth
                        K.box((x, .98, .02), (.18, .24, .05), "slate", .015)
                        for q in range(3):
                            K.box((x, .91 + q * .07, .047), (.12, .03, .02), "dark", 0)
                    for x in (-.40, .20, .80):
                        C.thorn(K, (x, .60, .06), (0, .02, 1), .40, .055)
                for x in (-.30, .50):                         # joints in the gold of the top edge
                    K.box((x, 3.375, .065), (.22, .06, .02), "dark", 0)
    with one(K):
        for s in (1, -1):                                        # roof slabs beside the ridge
            K.box((s * .43, .14, 3.44), (.24, 1.5, .05), "iron", .012)
            for i in range(5):
                K.box((s * .43, -.35 + i * .26, 3.47), (.17, .05, .03), "dark", 0)
        # the ridge under the ring, its front and rear boxes
        K.box((0, .15, 3.46), (.52, 2.0, .16), "slate", .02)
        for s in (1, -1):
            K.box((s * .24, .15, 3.545), (.07, 1.9, .05), "gold", .015)
        K.box((0, .15, 3.55), (.24, 1.3, .03), "dark", 0)


def _ccw(P):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))


def edge_box(K, c, size, w=.07, field="iron", edges="v"):
    """Block with thick gold edges on its upright corners and its lid."""
    x, y, z = c
    a, b, h = (q / 2 for q in size)
    P = [(-a + .09, -b), (a - .09, -b), (a, -b + .09), (a, b - .09), (a - .09, b), (-a + .09, b), (-a, b - .09), (-a, -b + .09)]
    with K.at(T(x, y, z)):
        K.plate([Vector(p) for p in P], [(.03, -h, "gold"), (0, -h + .015, "gold"), (0, -h + w, "gold"), (.015, -h + w + .012, "gold"), (.025, -h + w + .012, field), (.025, h - w - .01, field), (.0, h - w - .01, "gold"), (-.012, h - w + .01, "gold"), (-.012, h - .02, "gold"), (.012, h, "gold"), (.065, h, "gold"), (.075, h - .03, "slate"), (.09, h - .03, "slate")], .015, 1)
        for i in range(4):                                   # corner strips
            p, q = Vector(P[2 * i + 1]), Vector(P[(2 * i + 2) % 8])
            m = (p + q) / 2
            with K.at(T(m.x * .985, m.y * .985, 0), rz([-45, 45, 135, 225][i] + 90 * 0)):
                K.box((0, 0, 0), (.055, .115, size[2] - w), "gold", .015)


def core_front(K, low=True):
    """Front of the core: spiked upper plate, stretched face over the gate, skull chains, gold feet; the box with the daemon mask above."""
    M, w0, w1, H = quad((-CX, -.60, 1.40), (CX, -.60, 1.40), (-CX, -.98, 2.92), (CX, -.98, 2.92))
    M2, _, _, H2 = quad((-CX, -.98, 3.04), (CX, -.98, 3.04), (-CX, -.66, 3.45), (CX, -.66, 3.45))
    with one(K):
        with K.at(M2):
            C.panel(K, [(-CX - .02, -.02), (CX + .02, -.02), (CX + .02, H2), (-CX - .02, H2)], .09, .06, "iron", r=.02, sink=.012)
        with K.at(M):
            if low:
                K.prism([(-CX, H * .02), (-.44, H * .02), (-.44, H * .46), (.44, H * .46), (.44, H * .02), (CX, H * .02), (CX, H + .07), (-CX, H + .07)], -.02, .06, "iron", 0)
            else:
                K.box((0, H * .7, .02), (2 * CX, H * .7, .08), "iron", 0)
            for s in (1, -1):
                K.box((s * (CX - .035), H * .52, .035), (.11, H * 1.05, .15), "gold", .025)
                C.tooth(K, (s * (CX - .09), H - .08), (-s, -.6), .18, z=.05)
                C.studs(K, [(s * (CX - .035), H * t, .11) for t in (.2, .45, .7)], .024, "dark")
                C.thorn(K, (s * .43, H * .70, .055), (0, .06, 1), .40, .055)
            C.thorn(K, (0, H * .70, .055), (0, .06, 1), .40, .055)
            for x in (-.21, .21):
                K.box((x, H * .82, .055), (.22, .10, .04), "slate", .012)
                K.box((x, H * .82, .077), (.14, .04, .015), "dark", 0)
            K.sweep([(CX, H + .06, .05), (-CX, H + .06, .05)], [(-.05, -.05), (.05, -.05), (.05, .03), (.02, .06), (-.02, .06), (-.05, .03)], "gold", up=(0, 0, 1))
    if low:
        with one(K), K.at(M):
            K.sweep([(.42, .0, .05), (.42, H * .40, .05), (.32, H * .48, .05), (-.32, H * .48, .05), (-.42, H * .40, .05), (-.42, .0, .05)], [(-.045, -.06), (.04, -.06), (.04, .03), (.01, .06), (-.02, .06), (-.045, .03)], "slate")
            with K.at(T(0, H * .235, .06)):
                C.facehide(K, .76, .74, "flayed", 31, 1500)
    if low:
        with one(K), K.at(T(0, -.60, 0), FRONT):
            K.box((0, .95, -.02), (.84, .88, .10), "dark", 0)
            K.box((0, .98, .035), (.62, .60, .04), "hide", .015)
            for s in (1, -1):
                K.box((s * .50, 1.0, .02), (.22, .84, .14), "gold", .03)
                K.box((s * .50, 1.03, .09), (.11, .60, .03), "iron", .01)
                K.box((s * .50, .62, .05), (.24, .24, .20), "gold", .05)
                C.skull(K, (s * .50, .64, .17), .19, (0, 0, 1), "gold", up=(0, 1, 0))
                C.skull(K, (s * .40, .84, .13), .15, (0, 0, 1), "gold", up=(0, 1, 0))
                C.skull(K, (s * .40, 1.33, .11), .15, (0, 0, 1), "gold", up=(0, 1, 0))
            C.festoon(K, (-.38, .86, .13), (.38, .86, .13), .10, .10, 1, .16, (0, 0, 1), (0, -1, 0))
            C.festoon(K, (-.40, .68, .15), (.40, .68, .15), .05, .10, 1, .15, (0, 0, 1), (0, -1, 0))
            C.festoon(K, (-.38, 1.34, .11), (.38, 1.34, .11), .09, .10, 1, .15, (0, 0, 1), (0, -1, 0))
            for i in range(5):
                K.box((0, .60 + i * .07, .035), (.55, .03, .03), "slate", 0)
    with one(K):
        # box with the mask
        edge_box(K, (0, -1.10, 3.27), (.62, .50, .88))
        with K.at(T(0, -1.345, 3.28), FRONT):
            K.revolve([(.21, -.02), (.21, .02), (.18, .04), (.15, .04), (.14, .015, "dark"), (.01, .015, "dark")], "gold", 8, start=22.5, sy=1.25)
            K.skull((0, .02, .0), .33, "gold", "dark", (0, 0, 1))
            C.tooth(K, (0, -.37), (0, 1), .15, z=.02)
        for s in (1, -1):
            with K.at(scale(s, 1, 1), T(.29, -1.10, 3.27), SIDE):
                K.box((0, 0, .0), (.22, .50, .05), "slate", .015)
                K.box((0, .08, .02), (.14, .20, .03), "dark", .0)
                K.tube([(-.05, -.2, .03), (-.05, -.08, .035), (.06, -.05, .03)], .018, "rust", 5, 5)


def rear_box(K):
    with one(K):
        edge_box(K, (0, 1.12, 3.50), (.66, .46, .44), .06)
        for i in range(3):
            K.box((0, 1.04 + i * .08, 3.70), (.34, .03, .03), "dark", 0)
        with K.at(T(0, 1.345, 3.49), BACK):
            K.box((0, 0, .0), (.34, .20, .04), "slate", .012)


def ringmount(K):
    """Twelve-sided gun ring: riveted drum, groove, ribbed parapet; open inside (bone of the yaw)."""
    n, a = 12, 15.0
    K.revolve([(.86, 3.50, "dark"), (.97, 3.47, "ash"), (1.0, 3.50, "ash"), (1.0, 3.70, "ash"), (1.025, 3.72, "slate"), (1.025, 3.82, "slate"), (.985, 3.84, "slate"), (.95, 3.86, "dark"), (.965, 3.89, "ash"), (.99, 3.91, "ash"), (1.0, 4.02, "ash"), (.97, 4.055, "ash"), (.86, 4.055, "ash"), (.83, 4.02, "slate"), (.83, 3.80, "slate"), (.80, 3.78, "dark"), (.80, 3.52, "dark"), (.86, 3.50, "dark")], "ash", n, start=a, caps=False)
    for M in radial(n, 0):
        with K.at(M):
            r = cos(radians(15))
            for y in (-.15, 0, .15):
                K.box((r * .995, y, 3.965), (.045, .085, .09), "slate", .012)
                C.studs(K, [(1.022 * r, y, 3.77)], .026, "steel", (1, 0, 0))
            K.box((r * .985, 0, 3.60), (.05, .30, .15), "slate", .02)
            C.studs(K, [(r * 1.012, 0, 3.60)], .032, "steel", (1, 0, 0))
        with K.at(M, rz(15)):
            K.box((.995, 0, 3.60), (.055, .07, .22), "ash", .02)
            K.box((.915, 0, 4.055), (.11, .035, .02), "dark", 0)
    K.revolve([(.84, 3.545, "dark"), (.84, 3.575, "dark"), (.70, 3.575, "dark"), (.70, 3.545, "dark"), (.84, 3.545, "dark")], "dark", n, start=a, caps=False)


def cradle(K):
    """Yoke between ring and gun."""
    K.box((.02, -.86, 3.96), (.62, .30, .24), "dark", .03)
    for s in (1, -1):
        K.box((.02 + s * .40, -.72, 4.0), (.10, .40, .28), "slate", .03)
        K.cyl((.02 + s * .36, -.72, 4.08), (.02 + s * .49, -.72, 4.08), .09, "steel", n=10)


def ammo_box(K, c=(.485, .925), skulls=6):
    """Magazine turned 28 degrees: riveted edges, gold rear cap, heap of golden skulls and a chain on the lid."""
    with K.at(T(c[0], c[1], 0), rz(-28)):
        W, L0, L1, Z0, Z = .40, -.83, .82, 3.99, 4.535
        def sec(y, d=0.0, zb=Z0, zt=Z):
            return [(-W + .09 + d, y, zb + d), (W - .09 - d, y, zb + d), (W - d, y, zb + .09 + d), (W - d, y, zt - .09 - d), (W - .09 - d, y, zt - d), (-W + .09 + d, y, zt - d), (-W + d, y, zt - .09 - d), (-W + d, y, zb + .09 + d)]
        K.loft([sec(L0, .03), sec(L0 + .03), sec(L1 - .3)], "ash")
        for s in (1, -1):                                    # riveted iron edges of the lid
            K.box((s * (W - .055), -.13, Z - .035), (.12, 1.36, .05), "slate", .02, ry(s * 45))
            C.studs(K, [(s * (W - .045), L0 + .10 + i * .14, Z - .005) for i in range(9)], .026, "steel", (s, 0, 1))
        K.box((0, L0 + .055, Z + .005), (.60, .09, .035), "slate", .015)
        K.box((0, L0 - .005, (Z0 + Z) / 2), (.52, .05, .36), "ash", .02)
        C.studs(K, [(x, L0 - .03, z) for x in (-.21, .21) for z in (Z0 + .14, Z - .14)] + [(0, L0 - .03, Z - .14)], .03, "steel", (0, -1, 0))
        # gold cap over the rear, sloping in below
        K.loft([sec(L1 - .27, .012), sec(L1 - .27, -.035), sec(L1 - .10, -.035), sec(L1 - .02, -.02, Z0 + .06, Z - .03), sec(L1 + .02, .05, Z0 + .12, Z - .06)], "gold")
        K.box((0, L1 - .18, Z + .035), (.44, .05, .02), "dark", 0)
        with K.at(T(0, L1 + .01, 4.27), BACK):
            K.box((0, 0, .0), (.42, .20, .04), "slate", .01)
            for x in (-.13, 0, .13):
                K.box((x, 0, .02), (.08, .12, .03), "dark", 0)
        for s in (1, -1):                                    # cheeks: golden skull on a dark field
            with K.at(scale(s, 1, 1), T(W, 0, 4.26), SIDE):
                K.box((-.08, 0, -.012), (.98, .30, .05), "hide", .015)
                C.trim(K, [(-.52, .13), (.34, .13), (.34, -.13), (-.42, -.13)], .05, .04, closed=False)
                C.skull(K, (.10, 0, .035), .24, (0, 0, 1), "gold", up=(0, 1, 0))
                for x in (-.18, -.34):
                    C.tooth(K, (x, .11), (0, -1), .10)
        # lid: plates, chain, skulls, sinew
        K.box((.10, -.44, Z + .005), (.34, .30, .035), "slate", .015)
        K.box((.10, -.44, Z + .024), (.22, .18, .02), "dark", 0)
        K.box((-.16, .36, Z + .005), (.26, .22, .035), "slate", .015)
        C.chain(K, [(-W + .02, .0, Z + .02), (-.1, -.03, Z + .03), (.15, .02, Z + .03), (W - .02, .03, Z + .02)], .10)
        C.tendrils(K, (-.12, .06, Z - .0), .30, 6, .035, "flesh", 5, fork=False)
        for i, (x, y, z) in enumerate(((-.20, .02, .025), (-.05, -.03, .025), (-.13, .15, .025), (.02, .11, .025), (-.24, -.12, .025), (-.11, .06, .075))[:skulls]):
            C.skull(K, (x, y, Z + z), .16, (.3 * sin(i * 1.7), -.5, .9), "gold", up=(0, 1, 0))


def gunbody(K, skull=None):
    """Breech housing (follows the pitch): trimmed lid, sensor eye, padded mantlet with two straps."""
    z0, z1 = 3.94, 4.335
    lid = [(-.46, -1.02), (.30, -1.02), (.30, -1.20), (.50, -1.20), (.50, -.46), (.10, -.20), (-.34, -.20), (-.46, -.30)]
    K.prism(lid, z0, z1 - .03, "ash", .0)
    K.prism(lid, z1 - .05, z1, "ash", .02)
    with K.at(T(0, 0, z1 - .01)):
        C.trim(K, [(.47, -1.18), (.47, -.47), (.09, -.225), (-.33, -.225)], .085, .06, closed=False)
        C.tooth(K, (.43, -1.08), (-1, .2), .17, z=.005)
        C.tooth(K, (.24, -.36), (-.6, -1), .15, z=.005)
        K.box((-.40, -.66, .03), (.16, .50, .10), "steel", .035)
        C.studs(K, [(-.40, y, .08) for y in (-.84, -.48)], .026, "dark")
        K.box((.02, -.50, .012), (.34, .24, .035), "slate", .015)
        K.box((.28, -.80, .012), (.20, .34, .035), "slate", .015)
        for i in range(5):
            K.box((.28, -.92 + i * .06, .032), (.14, .028, .02), "dark", 0)
        if skull:
            K.skull((.02, -.66, .02), .20, "steel", "dark", (0, -.25, 1))
        for y in (-.98, -.30):
            C.studs(K, [(x, y, .012) for x in (-.24, .0)], .022)
    for s, x in ((-1, -.465), (1, .505)):
        with K.at(T(x, 0, 0), SIDE if s > 0 else rz(180) @ SIDE):
            K.box((s * -.74 , 4.12, .0), (.40, .24, .05), "slate", .015)
            for i in range(4):
                K.box((s * -.74 - .12 + i * .08, 4.12, .022), (.04, .17, .02), "dark", 0)
    # sensor: hexagon with a red eye and two lenses
    with K.at(T(.39, -1.20, 4.13), FRONT):
        K.revolve([(.18, -.02), (.18, .06), (.155, .085), (.135, .085), (.125, .055, "dark"), (.002, .055, "dark")], "slate", 6)
        for x, y, r, m in ((-.045, .04, .045, "red"), (.055, .03, .035, "star"), (.0, -.06, .038, "slate")):
            K.cyl((x, y, .04), (x, y, .075), r + .014, "steel", n=8, bevel=.005)
            K.ball((x, y, .072), (r, r, .025), m, 8, 5)
        C.studs(K, [(.155 * cos(radians(60 * k)), .155 * sin(radians(60 * k)), .08) for k in range(6)], .016)
    # mantlet: ribbed leather bag with straps
    x0 = -.145
    def ring_(y, w, h, zc=4.135):
        return [(x0 + w * spow(cos(2 * pi * k / 16), .55), y, zc + h * spow(sin(2 * pi * k / 16), .55)) for k in range(16)]
    ys = [-.90 - .036 * i for i in range(11)]
    K.loft([ring_(ys[0], .22, .18)] + [ring_(y, .275 - (.022 if i % 2 else 0) - .010 * max(i - 5, 0), .235 - (.020 if i % 2 else 0) - .010 * max(i - 5, 0)) for i, y in enumerate(ys)] + [ring_(ys[-1] - .02, .17, .12)], "rust")
    for x in (-.14, .10):
        K.tube([(x0 + x, -.88, 4.33), (x0 + x, -.98, 4.385), (x0 + x, -1.14, 4.378), (x0 + x, -1.27, 4.315), (x0 + x, -1.31, 4.18)], .038, "steel", 6, 9, flat=1.7)


def bolter(K):
    """Tier 2 barrel (bone level_2_gun): grey casing with a side pipe, golden skull, daemon-mouth muzzle."""
    from common_chaos_turret import maw
    x0 = -.25
    K.box((x0, -1.42, 4.13), (.29, .36, .23), "ash", .03)
    K.box((x0 - .02, -1.76, 4.13), (.38, .40, .26), "ash", .035)
    K.box((x0, -1.40, 4.245), (.15, .28, .03), "slate", .01)
    C.skull(K, (x0, -1.50, 4.27), .15, (0, -.3, 1), "gold", up=(0, 1, 0))
    K.box((x0 - .02, -1.76, 4.26), (.23, .26, .03), "slate", .01)
    for i in range(3):
        K.box((x0 - .08 + i * .06, -1.80, 4.277), (.035, .09, .02), "dark", 0)
    for s in (1, -1):
        for i in range(4):
            K.box((x0 - .02 + s * .19, -1.63 - i * .075, 4.13), (.02, .035, .15), "dark", 0)
        K.box((x0 + s * .148, -1.40, 4.13), (.02, .22, .10), "slate", 0)
        C.studs(K, [(x0 + s * .145, y, 4.21) for y in (-1.28, -1.55)], .018, "steel", (s, 0, 0))
    K.tube([(x0 + .13, -1.28, 4.10), (x0 + .25, -1.34, 4.11), (x0 + .26, -1.55, 4.11), (x0 + .25, -1.82, 4.10), (x0 + .10, -1.90, 4.10)], .042, "ash", 8, 14)
    for y in (-1.42, -1.52, -1.62, -1.72):
        K.ring((x0 + .258, y, 4.11), .043, .012, "steel", (0, 1, 0), 9, 4)
    K.cyl((x0, -1.94, 4.13), (x0, -2.06, 4.13), .08, "dark", n=10)
    with K.at(T(x0 + .02, -2.02, 4.125), scale(.62)):
        maw(K)


def cannon(K):
    """Tier 3 rotary cannon (bone level_3_cannon)."""
    x0, z0 = -.165, 4.175
    with K.at(T(x0, 0, z0), rx(90)):                          # local z = forwards
        K.revolve([(.20, 1.24, "slate"), (.185, 1.34), (.15, 1.46), (.17, 1.48), (.205, 1.50, "slate"), (.205, 1.60, "slate"), (.175, 1.62, "dark"), (.12, 1.63, "dark")], "ash", 14)
        for M in radial(7, 10):
            with K.at(M):
                K.box((.205, 0, 1.55), (.05, .075, .085), "steel", .015)
                K.box((.165, 0, 1.39), (.03, .035, .13), "dark", 0, ry(-18))
        for M in radial(6, 30):
            with K.at(M, T(.128, 0, 0)):
                K.revolve([(.057, 1.60), (.057, 2.40), (.067, 2.41), (.067, 2.52), (.055, 2.535), (.036, 2.535, "dark"), (.034, 2.45, "dark"), (.002, 2.45, "dark")], "smeared", 9)
                K.box((.057, 0, 1.98), (.012, .02, .50), "rust", 0)
        for z in (1.76, 2.26):
            K.revolve([(.10, z), (.185, z), (.195, z + .012), (.195, z + .045), (.185, z + .057), (.10, z + .057)], "slate", 12)
        K.revolve([(.062, 1.60), (.062, 2.52), (.072, 2.53), (.072, 2.60), (.058, 2.60), (.034, 2.60, "dark"), (.03, 2.54, "dark"), (.002, 2.54, "dark")], "steel", 10)


def belt(K, tier):
    """Ribbed ammunition feed from the breech round the ring to the magazine (bone of the yaw)."""
    P = [(-.42, -.62, 4.36), (-.60, -.52, 4.60), (-1.00, -.26, 4.74), (-1.13, .10, 4.55), (-1.05, .50, 4.34), (-.68, .86, 4.22), (-.10, .98, 4.22), (.12, .92, 4.22)] if tier == 2 else \
        [(-.44, -.66, 4.22), (-.82, -.72, 4.20), (-1.08, -.40, 4.14), (-1.20, .0, 4.20), (-1.24, .40, 4.30), (-.98, .82, 4.34), (-.45, 1.02, 4.28), (.12, .92, 4.24)]
    wide = 1 if tier == 2 else 1.35
    L = sum((Vector(b) - Vector(a)).length for a, b in zip(P, P[1:]))
    n = int(L / .062)
    C_ = [spline(P, i / n) for i in range(n + 1)]
    K.tube(C_, .042, "dark", 6, n)
    for i in range(n):                                       # flat links, every one a plate across the feed
        a, b = C_[i], C_[i + 1]
        with K.at(aim(a, b)):
            K.box((0, 0, .025), ((.15 if i % 2 else .135) * wide, .105, .036), "ash" if i % 2 else "slate", 0)


def tier12(K, tier):
    """Everything tiers 2 and 3 share, still parts, round core_body()."""
    low = tier == 2
    for s in (1, -1):
        with one(K):                                         # half a crate and its front beside the core
            with K.at(scale(s, 1, 1)):
                body_half(K, .5)
                a0, a1 = Vector((WF - .05, YF - .02, ZF)), Vector((WN - .05, YN - .02, ZN))
                K.loft([[(.5, p.y - .02, p.z), (p.x + .02, p.y - .02, p.z), (p.x + .02, p.y + .08, p.z), (.5, p.y + .08, p.z)] for p in (a0, a1)], "iron")
                K.tube([a0 + Vector((.015, -.01, 0)), a1 + Vector((.015, -.01, 0))], .058, "gold", 6)
                K.box((.68, YF - .02, ZF + .045), (.20, .12, .10), "gold", .02)
    for s in (1, -1):
        flank(K, s, low=low)
    roof_frame(K, .56)
    core(K, low)
    core_front(K, low)
    with one(K):
        chimney(K)
    pack(K, top=3.33, bottom=1.94, y0=.75, low=low)
    rear_box(K)
    for s in (1, -1):
        side_spikes(K, s, s < 0)


# ---- tier 3 -----------------------------------------------------------------------------------------------------------
FOOT = [(-1.13, -2.17), (1.13, -2.17), (2.10, -1.03), (2.10, 1.45), (1.10, 2.18), (-1.10, 2.18), (-2.10, 1.45), (-2.10, -1.03)]
RIM = [(-.62, -1.24), (.62, -1.24), (1.30, -.50), (1.30, 1.25), (.66, 1.74), (-.66, 1.74), (-1.30, 1.25), (-1.30, -.50)]


def skirt(K):
    """Eight-sided armoured skirt: gold foot and rim, a golden thorn on every slanting side, faces on the flanks, star at the back."""
    z0, z1, zt = -.05, .30, 2.13
    with one(K):
        K.plate([Vector(p) for p in FOOT], [(.05, z0, "gold"), (0, z0 + .03, "gold"), (0, .13, "gold"), (.02, .15, "gold"), (.02, .17, "gold"), (-.02, .19, "gold"), (-.02, .27, "gold"), (.02, .31, "gold"), (.06, .31, "gold"), (.07, .28, "iron")], .03, 1, cap=False)
    lo = [(x, y, z1 - .04) for x, y in ((x * .965, y * .965) for x, y in FOOT)]
    hi = [(x, y, zt) for x, y in RIM]
    def step(s):                                             # the gold foot steps out round the face buttresses
        for k0, k1, za, zb in ((0, .0, z0, .15), (.025, .025, .15, .185), (-.02, -.02, .185, .31)):
            K.prism([(s * (1.99 - za * .1), -.36), (s * (2.06 - k0), -.36 + k1), (s * (2.36 - k0), -.18 + k1), (s * (2.36 - k0), .90 - k1), (s * (2.06 - k0), 1.08 - k1), (s * (1.99 - za * .1), 1.08)], za, zb, "gold", 0)
    def side(i):
        a, b, c, d = (Vector(q) for q in (lo[i], lo[(i + 1) % n], hi[i], hi[(i + 1) % n]))
        M, w0, w1, H = quad(a, b, c, d)
        wedge(K, a, b, c, d, "iron", .8, mid=(0, .1))
        if i in (2, 6):
            step(1 if i == 2 else -1)
        K.tube([a, c], .04, "ash", 5)
        with K.at(M):
            if i in (1, 3, 5, 7):                            # slanting sides
                e = 0
                K.prism([(-.30, .02), (.30, .02), (.0, H * .62)], -.03, .07, "gold", .02)
                K.prism([(-.13, .10), (.13, .10), (.0, H * .42)], .05, .10, "gold", .012)
                C.studs(K, [(0, .18, .10)], .05, "dark")
                C.thorn(K, (0, H * .80, .0), (0, -.22, .95), .74, .10, n=8)
                for s in (1, -1):
                    C.tooth(K, (s * (w0 - .20), .02), (0, 1), .20, z=.0)
                    K.box((s * (w0 * .5 + w1 * .5 - .10), H * .52, .0), (.035, H * .9, .05), "slate", 0, rz(s * 14))
                    K.box((s * w1 * .62, H * .80, .015), (.13, .26, .05), "slate", .02)
                    K.box((s * w1 * .62, H * .80, .035), (.07, .17, .03), "dark", 0)
                    C.studs(K, [(s * (w0 * .62), H * t, .02) for t in (.30, .44)], .03)
            elif i in (2, 6):                                # flanks: buttress with the stretched face, chain of skulls
                q = 1 if i == 2 else -1
                x = (.42 - .21) * q
                with K.at(T(x, 0, 0)):
                    K.loft([[(u, v, z) for u, v in ((-w, 0), (w, 0), (w, h), (-w, h))] for w, h, z in ((.64, 1.28, -.05), (.57, 1.20, .16), (.53, 1.16, .20))], "iron")
                    K.box((0, .60, .20), (.94, .98, .06), "slate", .02)
                    K.box((0, .60, .225), (.80, .86, .04), "dark", .01)
                    for s in (1, -1):
                        K.box((s * .30, .94, .25), (.17, .20, .05), "slate", .012)
                        for u in range(3):
                            K.box((s * .30 - .05 + u * .05, .94, .28), (.025, .15, .02), "dark", 0)
                        C.studs(K, [(s * .51, y, .19) for y in (.12, .40, .68, 1.02)], .03)
                    with K.at(T(0, .52, .25)):
                        C.facehide(K, .84, .88, "flayed", 41 + i, 1500)
                C.festoon(K, (x - .52, H * .93, .05), (x + .52, H * .93, .05), .22, .12, 3, .20, (0, 0, 1), (0, -1, 0))
                for s in (1, -1):
                    C.skull(K, (x + s * .54, H * .93, .06), .20, (0, 0, 1), "gold", up=(0, 1, 0))
                    K.box((x + s * .78, H * .78, .015), (.13, .28, .05), "slate", .02)
                    K.box((x + s * .78, H * .78, .035), (.07, .18, .03), "dark", 0)
                    C.tooth(K, (x + s * .88, .02), (0, 1), .24, z=.0)
            elif i == 4:                                     # back: the star, a barred hatch, chain with skulls
                with K.at(T(-.05, H * .60, .0)):
                    K.revolve([(.50, -.03), (.50, .06), (.475, .085), (.42, .085), (.40, .06), (.40, -.03)], "gold", 24, caps=False)
                    K.revolve([(.40, -.01, "dark"), (.40, .02, "dark"), (.01, .02, "dark")], "dark", 24)
                    C.star8(K, .43, "gold", .055, w=.12)
                with K.at(T(.28, .22, .06)):
                    K.box((0, 0, 0), (.46, .52, .12), "slate", .03)
                    K.box((0, 0, .06), (.32, .38, .03), "dark", .01)
                    for u in range(4):
                        K.box((-.105 + u * .07, 0, .08), (.03, .38, .03), "ash", 0)
                    C.skull(K, (0, -.16, .11), .15, (0, 0, 1), "gold", up=(0, 1, 0))
                C.festoon(K, (-w0 + .16, .20, .05), (.02, .14, .06), .10, .11, 2, .17, (0, 0, 1), (0, -1, 0))
                for s in (1, -1):
                    C.tooth(K, (s * (w0 - .18), .02), (0, 1), .24, z=.0)
                    C.thorn(K, (s * (w1 - .05), H * .90, .0), (0, -.16, .97), .70, .095, n=8)
                C.thorn(K, (-.40, H * .72, .06), (0, -.10, .98), .55, .08, n=8)
            else:                                            # front halves beside the pillar
                for s in (1, -1):
                    K.box((s * (w1 + .06), H * .84, .015), (.15, .28, .05), "slate", .02)
                    K.box((s * (w1 + .06), H * .84, .035), (.08, .19, .03), "flesh", 0)
                    C.tooth(K, (s * (w0 - .26), .02), (0, 1), .26, z=.0)
                    K.box((s * (w0 * .5 + w1 * .5 + .04), H * .40, .0), (.035, H * .75, .05), "slate", 0, rz(s * 9))
    n = 8
    for i in (4, 3, 5, 2, 6, 1, 7, 0):
        with one(K):
            side(i)
    with one(K):
        K.sweep(hi, [(-.16, -.05), (.05, -.07), (.075, -.02), (.055, .055), (-.02, .09), (-.12, .085), (-.17, .05)][::-1], "gold", closed=True)
        K.prism([(x * .9, y * .9) for x, y in RIM], zt - .03, zt + .035, "slate", 0)


def pillar(K):
    """Spiked rampart before the gun: skin and faces stretched down its front, ring handle at the foot."""
    W = .455
    S = [(-2.42, -.07), (-2.46, .05), (-2.46, .58), (-1.90, 1.50), (-1.90, 2.86), (-1.78, 3.16), (-1.42, 3.30), (-.80, 3.30), (-.80, -.07)]
    with one(K):
        with K.at(SIDE):
            K.prism(S, -W, W, "iron", .05)
            for s in (1, -1):                                    # riveted cheek plates and vents
                with K.at(scale(1, 1, s)):
                    K.prism([(-1.80, 1.62), (-1.80, 2.80), (-1.60, 3.06), (-1.10, 3.06), (-1.10, 1.62)], W - .02, W + .05, "slate", .02)
                    for u in range(3):
                        K.box((-1.42, 2.22 + u * .16, W + .055), (.40, .07, .04), "dark", 0)
                    C.studs(K, [(-1.72, 1.80 + u * .28, W + .05) for u in range(4)], .03)
                    K.prism([(-2.36, .10), (-2.36, .52), (-1.86, 1.38), (-1.60, 1.38), (-1.60, .10)], W - .02, W + .04, "slate", .02)
        # iron rails with bolts along both edges of the front
        R = [(-2.47, .02), (-2.47, .585), (-1.91, 1.50), (-1.91, 2.84), (-1.79, 3.165), (-1.40, 3.31)]
        for s in (1, -1):
            K.sweep([(s * (W - .06), y, z) for y, z in R], [(-.06, -.03), (.06, -.03), (.06, .045), (.03, .065), (-.03, .065), (-.06, .045)], "slate", up=(s * 0, -1, .15))
            for (y0, z0), (y1, z1) in zip(R, R[1:]):
                L = math.hypot(y1 - y0, z1 - z0)
                m = max(1, int(L / .28))
                o = Vector((0, -(z1 - z0), (y1 - y0))).normalized()
                C.studs(K, [Vector((s * (W - .06), y0 + (y1 - y0) * (k + .5) / m, z0 + (z1 - z0) * (k + .5) / m)) + o * .06 for k in range(m)], .028, "steel", o)
    with one(K):
        # field with the flayed bodies
        with K.at(T(0, -1.905, 0), FRONT):
            with K.at(T(0, 2.60, .0)):
                C.facehide(K, .66, .74, "flayed", 51, 1300)
            with K.at(T(0, 1.88, .0)):
                C.facehide(K, .64, .62, "flayed", 52, 1100)
        M, w0, w1, H = quad((-W, -2.46, .58), (W, -2.46, .58), (-W, -1.90, 1.50), (W, -1.90, 1.50))
        with K.at(M):
            with K.at(T(0, H * .5, .0)):
                C.horror(K, .52, "flayed", 53, 800)
                C.sinews(K, .5, .8, 5, .03, "skin", 4)
            for s in (1, -1):
                K.box((s * .27, H * .42 + .16 * s, .02), (.12, .30, .05), "slate", .015)
    with one(K):
        with K.at(T(0, -2.465, 0), FRONT):
            K.box((0, .32, .0), (.62, .44, .05), "slate", .02)
            C.festoon(K, (-.31, .58, .05), (.31, .58, .05), .15, .10, 1, .17, (0, 0, 1), (0, -1, 0))
            for s in (1, -1):
                C.skull(K, (s * .32, .60, .07), .17, (0, 0, 1), "gold", up=(0, 1, 0))
            K.box((0, .22, .04), (.12, .10, .08), "gold", .02)
            K.ring((0, .11, .07), .115, .028, "gold", (0, .15, 1), 16, 6)
    with one(K):
        for (y, z), d in (((-1.90, 2.72), (0, -1, .10)), ((-1.90, 2.14), (0, -1, .02)), ((-2.05, 1.27), (0, -.86, .52)), ((-2.33, .80), (0, -.86, .52))):
            C.thorn(K, (0, y, z), d, .58, .085, n=8)


def rear_trophy(K):
    """Skull with a long tongue on the louvre at the back of the pack."""
    with one(K), K.at(T(0, 1.44, 2.70), BACK):
        K.revolve([(.23, -.02), (.23, .05), (.20, .08), (.15, .08), (.14, .05, "dark"), (.01, .05, "dark")], "ash", 6)
        C.skull(K, (0, .02, .11), .26, (0, .1, 1), "bone", up=(0, 1, 0))
        K.tube([(0, -.10, .16), (.02, -.24, .21), (-.03, -.42, .17), (.03, -.62, .22)], [.05, .05, .035, .006], "flesh", 6, 8, flat=1.5)


# ---- glow while an upgrade is bought -----------------------------------------------------------------------------------
def skirt_heart(K):
    """Dark body inside the skirt; not seen when its plates stand."""
    with one(K):
        K.loft([[(x * .74, y * .74, z) for x, y in P] for P, z in ((FOOT, 0), (RIM, 2.06))], "dark")


def em_louvre(K, name, w, h, **k):
    """Between the blades of louvre(w, h), in its frame."""
    with ember(K, name, (0, 0, -.07), (0, 0, .101), **k):
        K.box((0, 0, -.07), (w - .10, h - .10, .02), "rift", 0)


def em_eyes(K):
    """The ribbed eyes on both flanks open: a burning pupil."""
    for s in (1, -1):
        with K.at(scale(s, 1, 1), T(WN - .06, .06, 2.465), ry(-7), SIDE):
            with ember(K, f"em_eye{'lr'[s > 0]}", (0, 0, .12), (0, 0, .045), lo=.90):
                K.revolve([(.15, .22, "rift"), (.235, .285, "rift"), (.165, .365, "rift"), (.095, .40, "glow"), (.008, .405, "glow")], "rift", 18)


def em_well(K):
    """Fire in the gun's well, on both sides of the ridge."""
    for s in (1, -1):
        c = (s * .42, .15, 3.40)
        with ember(K, f"em_well{'lr'[s > 0]}", c, (0, 0, .135), lo=(.55, .8, 1)):
            K.box(c, (.24, 1.2, .04), "rift", 0)


def em_crate(K):
    """Tier 1: vents of the pack, a line of fire round its foot, the lock and the hatches of the front."""
    with K.at(T(0, .95, 3.31 - .008)):
        em_louvre(K, "em_top", .54, .70)
    with K.at(T(0, 1.425, (1.94 + 3.31) / 2 - .05), BACK):
        em_louvre(K, "em_back", .52, 3.31 - 1.94 - .36)
    k, c = .80, Vector((0, .10))
    with ember(K, "em_foot", (*c, ZR), (0, 0, 0), lo=(1.17, 1.17, 1), hi=(1.27, 1.27, 1)):
        K.sweep([(c.x + x * k, c.y + (y - c.y) * k, ZR + .012) for x, y in ((-.50, .58), (-.50, -.31), (-.36, -.49), (.36, -.49), (.50, -.31), (.50, .58))], [(-.05, -.03), (.05, -.03), (.05, .025), (-.05, .025)], "rift")
    M, w0, w1, H = quad((-WF, YF, ZF), (WF, YF, ZF), (-WN, YN, ZN), (WN, YN, ZN))
    with K.at(M):
        with ember(K, "em_lock", (0, .385, -.06), (0, 0, .150), lo=.6):
            K.cyl((0, .385, -.07), (0, .385, -.05), .142, "rift", n=8, bevel=0)
        for s in (1, -1):
            with ember(K, f"em_hatch{'lr'[s > 0]}", (s * .29, .42, -.06), (0, 0, .112), lo=.7):
                K.box((s * .29, .42, -.06), (.11, .29, .02), "rift", 0)


def em_front(K):
    """Tier 2: the furnace behind the skull chains."""
    with K.at(T(0, -.60, 0), FRONT):
        with ember(K, "em_furnace", (0, .98, 0), (0, 0, .07), lo=.75):
            K.box((0, .98, 0), (.57, .55, .02), "rift", 0)


def em_gun(K):
    """Louvres of the breech; turns with the gun."""
    with ember(K, "em_gun", (.28, -.80, 4.27), (0, 0, .092), lo=.7, under="bone_turret_vert"):
        K.box((.28, -.80, 4.27), (.155, .29, .02), "rift", 0)


def em_skirt(K):
    """Tier 3: a moat of fire on the deck and burning edges down the skirt."""
    c = (0, .1, 2.11)
    with ember(K, "em_moat", c, (0, 0, .075), lo=(.90, .90, 1)):
        K.sweep([(x * .80, .1 + (y - .1) * .80, 2.11) for x, y in RIM], [(-.11, -.02), (.11, -.02), (.11, .02), (-.11, .02)][::-1], "rift", closed=True)
    k = .94
    with ember(K, "em_edges", c, (0, 0, 0), lo=(1.035, 1.035, 1), hi=(1.082, 1.082, 1)):
        for (x0, y0), (x1, y1) in zip(FOOT, RIM):
            K.tube([(x0 * .965 * k, .1 + (y0 * .965 - .1) * k, .30), (x1 * k, .1 + (y1 - .1) * k, 2.06)], .05, "rift", 6, 1)
