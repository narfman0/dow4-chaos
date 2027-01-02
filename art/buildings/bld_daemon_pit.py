"""Chaos daemon pit: flesh-rock mound with a ringed summoning floor, palisade of planks and spears, the wheel over the gate, impaled remains.
The front of the mound is a gate: a cleft 2 x CW wide from y = YB to the outside, shut by two halves of the slope (gatel, gater: they turn round the
middle of the mound and lie on the slope beside it) and by the two halves of the summoning floor (leafl, leafr: they tip up). The turning ring hangs on
"ringup", which stands it up behind the opening."""
from common_chaos_pit import *
import common_chaos_pit as CP
from staged import *

K = SKit("chaos", "bld_daemon_pit", box=((-5.57, -8.60, -.42), (5.66, 5.88, 7.03)))
C.LOW = True
materials(K, 1.2, .84, star=.9)
pit_materials(K, 1.0, 1.35, 1.95)
fires(K)
count = watch(K, globals())
wholes("skull chain torso plank lance fence spear guts", globals(), vars(C), vars(CP))
CW, YB, FL = 1.80, 1.20, -.115                                # half width of the cleft, its back wall, its floor (the game's own lies at -.08)
SIDES = (("l", -1), ("r", 1))
FOOT = [(.02, 5.86), (2.92, 5.53), (4.95, 2.94), (5.62, .07), (5.05, -2.86), (3.02, -5.24), (.02, -5.98), (-2.88, -5.04), (-5.34, -2.91), (-5.54, .07), (-5.29, 2.94), (-2.88, 5.02)]
LIP = [(3.30 * cos(radians(30 * k)), 3.24 * sin(radians(30 * k))) for k in range(12)]


PROF = [(0, -.33, .15), (.10, -.12, .4), (.22, .14, .6), (.34, .38, .8), (.46, .62, .95), (.57, .86, 1), (.67, 1.10, 1), (.76, 1.36, .95), (.84, 1.62, .8), (.91, 1.86, .55), (.96, 2.03, .3), (1.0, 2.10, .1)]


# ---- cutting solids ----------------------------------------------------------------------------------------------------
def caught(fn):
    """What fn builds, as a mesh of its own instead of a part of the model."""
    old, sp, K.bm, K._split = K.bm, K._split, bmesh.new(), None
    old_lay, K.lay = K.lay, K.bm.verts.layers.int.new("bone")
    fn()
    b, K.bm, K.lay, K._split = K.bm, old, old_lay, sp
    return b


def carve(b, planes, fill="mound"):
    """Copy of the closed solid b with only what lies on the positive side of each plane (point, normal); the cuts are closed with `fill`."""
    b = b.copy()
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)      # (a turned ring comes with its first outline twice)
    for p, n in planes:
        bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], dist=1e-5, plane_co=p, plane_no=n, clear_inner=True)
        es = [e for e in b.edges if len(e.link_faces) == 1]
        if es:
            for f in bmesh.ops.holes_fill(b, edges=es, sides=0)["faces"]:
                f.material_index = K.mi(fill)
    return b


def put_in(b, emit=None):
    """A mesh in world coordinates becomes part of the model."""
    if not b.faces:
        return b.free()
    names = list(K.mat_index)
    b.verts.index_update()
    m, K._m = K._m, Matrix()
    (emit or K.emit)([v.co.copy() for v in b.verts], [[v.index for v in f.verts] for f in b.faces], [names[f.material_index] for f in b.faces])
    K._m = m
    b.free()


@contextmanager
def parted(ymax, fill="slate"):
    """Solids built inside are shared out: over the cleft (|x| < CW, y < ymax) to the two floor leaves, the rest stays fixed; large ones are cut."""
    base, e = K.emit, .012

    def zone(p):
        return ("leafl" if p.x < 0 else "leafr") if abs(p.x) < CW and p.y < ymax else None

    def emit(verts, faces, mat, smooth=True):
        W = [K._m @ Vector(v) for v in verts]
        c = sum(W, Vector()) / len(W)
        big = max(max(v[i] for v in W) - min(v[i] for v in W) for i in range(3))
        M, K._m = K._m, Matrix()
        if big < .45 or len({zone(v) for v in W}) == 1:
            z = zone(c)
            if z:
                with K.on(z):
                    base(W, faces, mat, smooth)
            else:
                base(W, faces, mat, smooth)
        else:
            b = bmesh.new()
            vs = [b.verts.new(v) for v in W]
            for i, f in enumerate(faces):
                b.faces.new([vs[k] for k in f]).material_index = K.mi(mat if isinstance(mat, str) else mat[i])
            for z, s in (("leafl", -1), ("leafr", 1)):
                with K.on(z):
                    put_in(carve(b, [((s * e, 0, 0), (s, 0, 0)), ((s * CW, 0, 0), (-s, 0, 0)), ((0, ymax, 0), (0, -1, 0))], fill), base)
                put_in(carve(b, [((s * (CW + .004), 0, 0), (s, 0, 0))], fill), base)
            put_in(carve(b, [((CW, 0, 0), (-1, 0, 0)), ((-CW, 0, 0), (1, 0, 0)), ((0, ymax + .004, 0), (0, 1, 0))], fill), base)
            b.free()
        K._m = M
    K.emit = emit
    yield
    del K.emit


_f, _g = polar(FOOT), polar(LIP)


def slope(x, y):
    """Height of the mound outside its lip, without the folds."""
    a, r = atan2(y, x), math.hypot(x, y)
    t = min(1, max(0, (_f(a) - r) / (_f(a) - _g(a))))
    for p, q in zip(PROF, PROF[1:]):
        if t <= q[0] + 1e-9:
            return p[1] + (q[1] - p[1]) * (t - p[0]) / (q[0] - p[0])


def rock():
    mound(K, FOOT, LIP, PROF, [(.955, 2.12), (.915, 2.04), (.905, 1.80), (.900, 1.44)], seed=4, amp=.26, n=126, rows=24)


def ground():
    """The mound with the cleft cut out of it: cut along the three walls, what lies between thrown away, the walls drawn from the open edge."""
    b = caught(rock)
    for co, no, hit in (((-CW, 0, 0), (1, 0, 0), lambda f: min(v.co.y for v in f.verts) < YB), ((CW, 0, 0), (1, 0, 0), lambda f: min(v.co.y for v in f.verts) < YB),
                        ((0, YB, 0), (0, 1, 0), lambda f: abs(f.calc_center_median().x) < CW)):
        F = [f for f in b.faces if hit(f)]
        bmesh.ops.bisect_plane(b, geom=list({v for f in F for v in f.verts}) + list({e for f in F for e in f.edges}) + F, dist=1e-5, plane_co=co, plane_no=no)
    bmesh.ops.delete(b, geom=[f for f in b.faces if abs(f.calc_center_median().x) < CW and f.calc_center_median().y < YB], context="FACES")
    edge = [e for e in b.edges if len(e.link_faces) == 1]
    at = {}
    for e in edge:
        for v in e.verts:
            at.setdefault(v, []).append(e.other_vert(v))
    loop = [next(iter(at))]
    while True:
        q = [v for v in at[loop[-1]] if len(loop) < 2 or v is not loop[-2]][0]
        if q is loop[0]:
            break
        loop.append(q)
    print("NEW cleft edge", len(loop), "of", len(at))
    corner = lambda v: abs(abs(v.co.x) - CW) < 1e-3 and abs(v.co.y - YB) < 1e-3
    i = next(i for i, v in enumerate(loop) if corner(v))
    loop = loop[i:] + loop[:i + 1]
    run, runs = [loop[0]], []
    for v in loop[1:]:
        run.append(v)
        if corner(v):
            runs.append(run); run = [v]
    back = []
    for r in runs:
        if all(abs(v.co.y - YB) < 1e-3 for v in r):
            back += r
        else:
            b.faces.new(r).material_index = K.mi("mound")
    b.faces.new(back).material_index = K.mi("mound")
    put_in(b)


def slope_guts():
    for p, d, L, r, s in (((-3.9, -4.1, .16), (1, -.7, 0), 1.3, .10, 1), ((2.7, -4.3, .22), (1, .35, 0), 1.0, .09, 2), ((4.5, 2.6, .18), (-.5, 1, .05), 1.2, .10, 3),
                          ((-4.75, 2.35, .15), (.35, 1, 0), 1.1, .09, 4), ((1.6, 4.5, .35), (.8, .5, -.1), .9, .08, 6)):
        guts(K, Vector(p) + Vector((0, 0, .02)), d, L, r * .62, s)


# ---- the gate ----------------------------------------------------------------------------------------------------------
def gate(n, s):
    """Half of the front slope: rock on an iron frame with planks; what stood on it goes along."""
    b = caught(rock)
    bmesh.ops.translate(b, verts=b.verts, vec=(0, 0, .05))
    k = .926
    put_in(carve(b, [((s * .012, 0, 0), (s, 0, 0)), ((s * (CW - .012), 0, 0), (-s, 0, 0)), ((0, 0, FL + .01), (0, 0, 1)), ((0, -5.65, -.08 - .95), (0, -k, 1))], "dark"))
    b.free()
    on = lambda x, r, h: Vector((s * x, -sqrt(r * r - x * x), slope(s * x, -sqrt(r * r - x * x)) + h))
    for x, w, h in ((.13, .22, .10), (1.66, .20, .09)):       # iron frame: seam, outer edge, two bands
        K.sweep([on(x, r, h) for r in (5.60, 5.0, 4.4, 3.8, 3.34)], [(-w / 2, -.16), (w / 2, -.16), (w / 2, .06), (-w / 2, .06)], "slate")
        C.studs(K, [on(x, r, h + .06) for r in (5.3, 4.7, 4.1, 3.5)], .055, "gold", (0, -.68, .73))
    for r in (5.18, 3.92):
        K.sweep([on(x, r, .10) for x in (.10, .62, 1.15, 1.70)], [(-.10, -.16), (.10, -.16), (.10, .05), (-.10, .05)], "dark", up=(0, -.68, .73))
    for x, r0, r1, sd in ((.56, 5.42, 3.66, 1), (1.14, 5.34, 3.62, 2)):
        plank(K, on(x, r0, .09), on(x + .04, r1, .11), .25, .10, up=(0, -.68, .73), mat="rust", nails=False, seed=sd)
    if s < 0:                                                 # strip over the seam
        K.sweep([on(.0, r, .135) for r in (5.62, 5.0, 4.4, 3.8, 3.36)], [(-.07, -.10), (.07, -.10), (.07, .07), (-.07, .07)], "gold")
        guts(K, (-1.5, -4.2, .58), (-.1, -1, -.55), .7, .05, 5)
    z = slope(s * .9, -4.75) + .34
    fence(K, (s * .36, -4.80, z), (s * 1.50, -4.60, z), 2, .52, .16, .13, .034, .30, .62)


def cleft():
    """Inside of the cleft: plated floor, ribs of bone and iron on both walls, embers between them, the burning maw at the back."""
    K.box((0, (YB - 5.62) / 2, (FL - .42) / 2), (2 * CW - .02, YB + 5.62, FL + .42), "dark", 0)
    for i in range(9):
        K.box((.02 * (-1) ** i, .72 - i * .73, FL - .012), (3.36 - .12 * (i % 2), .60, .05), ("slate", "rust", "iron")[i % 3], 0, rz(1.2 * (-1) ** i))
    for s in (1, -1):
        for i, y in enumerate((.62, -.20, -1.02, -1.84, -2.66, -3.48, -4.1)):
            top = min(1.40, slope(CW, y) - .22 if y < -2.8 else 9)
            K.tube([(s * 1.84, y, FL - .1), (s * 1.825, y - .05, FL + (top - FL) * .5), (s * 1.82, y, top)], [.11, .095, .07], "iron" if i % 2 else "oldbone", 5, 4)
            if i < 5:
                h = min(1.0, top - .25)
                K.box((s * 1.785, y - .41, .10 + h / 2), (.07, .26, h), "rift", 0)
        for y, z in ((-.61, 1.22), (-2.25, 1.22)):
            C.skull(K, (s * 1.84, y, z), .26, (-s, -.3, .3), "oldbone")
    n, rnd = 18, random.Random(5)                             # the maw
    R = [1 + (.10 if i % 2 else -.08) + rnd.uniform(-.05, .05) for i in range(n)]
    L = lambda k, y: [(1.22 * R[i] * k * cos(2 * pi * i / n), y, .66 + .60 * R[i] * k * sin(2 * pi * i / n)) for i in range(n)]
    K.loft([L(1, YB + .05), L(.96, YB - .05), L(.5, YB - .07)], "rift")
    K.tube([(1.45 * cos(radians(a)), YB - .04, .62 + .76 * sin(radians(a))) for a in range(-30, 211, 24)], [.10, .13, .10, .14, .11, .13, .10, .14, .10, .13, .10], "flesh", 6, 20)
    for a in (35, 62, 90, 118, 145):
        p = Vector((1.36 * cos(radians(a)), YB - .07, .62 + .70 * sin(radians(a))))
        K.tube([p, p.lerp(Vector((0, YB - .10, .55)), .36)], [.07, .006], "oldbone", 5)


def causeway():
    """Iron plates on bones from the gate down to the ground."""
    for i, (y, z, d, r) in enumerate(((-5.90, -.115, .66, 0), (-6.58, -.12, .64, 0), (-7.24, -.11, .62, 2), (-7.86, -.19, .62, 11), (-8.36, -.315, .50, 15))):
        w = 3.50 - .10 * i
        with one(K):
            K.box((.03 * (-1) ** i, y, z - .09), (w, d, .18), ("iron", "rust", "slate")[i % 3], .04, rz(1.5 * (-1) ** i) @ rx(r))
            for s in (1, -1):
                K.box((s * (w / 2 - .14), y, z + .005), (.20, d * .96, .04), "gold", 0, rz(1.5 * (-1) ** i) @ rx(r))
                C.studs(K, [(s * (w / 2 - .14), y, z + .025)], .05, "dark")
    for s in (1, -1):                                         # thigh bones laid along both edges, ribs beside them
        for y0, y1, z in ((-5.75, -6.95, -.16), (-7.05, -8.15, -.24)):
            K.tube([(s * 1.84, y0, z), (s * 1.80, y0 - .18, z + .02), (s * 1.81, y1 + .18, z + .0), (s * 1.85, y1, z - .03)], [.13, .07, .07, .12], "oldbone", 6, 7)
        for y in (-6.15, -7.0, -7.85):
            K.tube([(s * 1.92, y, -.40), (s * 2.10, y - .05, .05), (s * 1.96, y - .10, .42)], [.075, .06, .008], "oldbone", 5, 5)


# ---- the summoning floor ----------------------------------------------------------------------------------------------
def floor():
    n = 12
    with parted(YB):
        K.revolve([(3.02, 1.46), (3.02, 1.70), (2.74, 1.70), (2.74, 1.60), (2.60, 1.60, "dark"), (2.60, 1.46, "dark"), (3.02, 1.46)], "slate", n, start=0, caps=False)
        for M in radial(n, 0):                                # joints of the dark walkway, spikes on the ring
            with K.at(M):
                K.box((2.89, 0, 1.70), (.30, .06, .05), "dark", 0)
            with K.at(M, rz(15)):
                K.box((2.80, 0, 1.705), (.18, .70, .04), "iron", .015)
        K.revolve([(2.67, 1.48), (2.67, 1.84), (2.62, 1.90), (2.42, 1.90), (2.37, 1.84), (2.37, 1.48), (2.67, 1.48)], "gold", n, start=0, caps=False)
        for M in radial(n, 0):
            with K.at(M, T(2.52, 0, 1.88)):
                K.revolve([(.095, -.02, "dark"), (.08, .16, "dark"), (.055, .20, "dark"), (.085, .27, "gold"), (.06, .40, "gold"), (.004, .66, "gold")], "gold", 5)
            with K.at(M, rz(15)):
                K.box((2.43, 0, 1.905), (.16, .16, .05), "rust", .02)
                C.studs(K, [(2.44, y, 1.90) for y in (-.45, .45)], .04, "dark")
                C.tooth(K, (2.38, 0), (-1, 0), .15, z=1.80)
        K.revolve([(2.40, 1.46), (2.40, 1.61), (1.70, 1.61), (1.70, 1.46), (2.40, 1.46)], "dark", n, start=0, caps=False)
    with parted(9):
        K.revolve([(.02, 1.46), (1.74, 1.46), (1.74, 1.66, "dark"), (1.68, 1.70), (.98, 1.72), (.96, 1.69, "dark"), (.92, 1.69, "dark"), (.90, 1.735), (.02, 1.75)], "slate", 32)
        for M in radial(8, 0):
            if abs(M[1][0]) < .9:                             # (the seam of the two leaves is the joint at the front and at the back)
                with K.at(M):
                    K.box((1.32, 0, 1.71), (.66, .035, .03), "dark", 0)
        for M in radial(8, 22.5):
            with K.at(M, T(.98, 0, 1.72)):
                C.arrow3(K, .66, .60, .07, .05, neck=.50, stem=.44)
                C.studs(K, [(.66 * .60, 0, .12)], .054, "dark")
    for n, s in SIDES:                                        # beams under the leaves, seen when they stand up
        with K.on(f"leaf{n}"):
            for y in (-2.45, -1.2, 0, 1.15):
                K.box((s * .90, y, 1.43), (1.66, .16, .10), "iron", 0)
            K.box((s * .07, -.55, 1.43), (.10, 4.3, .12), "gold", 0)


def ring():
    """Inner ring with teeth: it creeps round."""
    K.revolve([(2.02, 1.58), (2.02, 1.76), (1.98, 1.80), (1.80, 1.80), (1.76, 1.76), (1.76, 1.58), (2.02, 1.58)], "gold", 24, start=0, caps=False)
    for M in radial(12, 0):
        with K.at(M):
            C.tooth(K, (1.99, 0), (1, 0), .30, z=1.70)
            K.box((1.89, 0, 1.80), (.14, .20, .05), "gold", .02)
            C.studs(K, [(1.89, 0, 1.825)], .045, "dark")
    for M in radial(12, 15):
        with K.at(M):
            K.box((1.89, 0, 1.80), (.12, .05, .03), "dark", 0)


def sheet(name, s, r0, r1, rin, z, mat):
    """Half a sun of light inside the floor leaf of side s: its rays go out between the arrows (radius r1), at the arrows it ends at rin."""
    K.part(name, (0, 0, z))
    K.under(name, "leafl" if s < 0 else "leafr")
    K.aside.add(name)
    P = []
    for q in (-90, -45, 0, 45, 90):
        for d, r in ((-13.5, rin), (-7, r1 * .90), (-3.5, r1 * .95), (0, r1), (4, r1 * .92), (7.5, r1 * .96), (13.5, rin * .96)):
            if abs(q + d) <= 90:
                a = radians(max(-89, min(89, q + d)))
                P.append((s * r * cos(a), r * sin(a)))
    P += [(s * r0 * cos(radians(a)), r0 * sin(radians(a))) for a in (89, 45, 0, -45, -89)]
    with K.on(name):
        K.prism(P, z, z + .02, mat, 0)


def fire():
    """What shines in the floor: work = the disc between the arrows and the gap round the ring, make = arrow after arrow, study = the eye."""
    W = 6
    for n, s in SIDES:
        sheet(f"heat{n}", s, .46, 1.62, .97, 1.655, "rift")
        K.key("work", f"heat{n}", *[(W * i / 8, dict(move=(0, 0, .088), size=(1.03 - .09 * (i % 2),) * 2 + (1,))) for i in range(9)])
        sheet(f"halo{n}", s, .04, 1.58, .90, 1.60, "rift")
        K.key("study", f"halo{n}", *[(W * i / 4, dict(move=(0, 0, .15), size=((.50, 1.0)[i % 2],) * 2 + (1,))) for i in range(5)])
    K.part("blaze", (0, 0, 1.50))
    K.under("blaze", "ringup"); K.aside.add("blaze")
    K.key("work", "blaze", *[(W * i / 6, dict(move=(0, 0, .125 + .02 * (i % 2)))) for i in range(7)])
    with K.on("blaze"):
        R = [(2.34, 2.24, 2.32, 2.20)[i % 4] for i in range(32)]     # a ragged hoop
        L = lambda r, z: [((r or R[i]) * cos(2 * pi * i / 32), (r or R[i]) * sin(2 * pi * i / 32), z) for i in range(32)]
        K.loft([L(0, 1.50), L(0, 1.53), L(2.05, 1.53), L(2.05, 1.50), L(0, 1.50)], "rift", caps=(False, False))
    for k in range(8):
        a = -67.5 - 45 * k                                     # from the front round
        name = f"arrow{k}"
        K.part(name, (0, 0, 1.54)); K.under(name, "leafr" if cos(radians(a)) > 0 else "leafl"); K.aside.add(name)
        on = dict(move=(0, 0, .262))
        K.key("make", name, (0, {}), (k, {}), (k + 1, on), (8, on), ease=False)
        with K.on(name), K.at(rz(a), T(.97, 0, 1.535)):
            C.arrow3(K, .69, .62, .045, .035, neck=.50, stem=.46, mat="glow")
    K.part("eye", (0, 0, 1.735)); K.under("eye", "leafl"); K.aside.add("eye")
    K.key("study", "eye", *[(W * i / 4, dict(move=(0, 0, .05), size=(1.0, 1.45)[i % 2])) for i in range(5)])
    K.key("build", "eye", (0, dict(size=NO)), (.95 * BT, dict(size=NO)), (.98 * BT, {}))
    with K.on("eye"), K.at(T(0, 0, 1.735)):
        C.eye_star(K, .52, h=.52 * .13)


# ---- what stands on it ---------------------------------------------------------------------------------------------------
# planks on the lip: x, y, top of the slant, tip of the spear (0 = none), skull on the spear
POSTS = [(-1.41, 2.85, 3.75, 4.42, 1), (1.41, 2.85, 3.75, 4.45, 1), (2.90, 1.28, 3.75, 4.45, 0), (3.17, .06, 4.16, 4.95, 0), (3.14, -.44, 4.14, 4.66, 0), (2.63, -1.77, 3.78, 4.48, 0), (1.32, -2.88, 4.40, 4.94, 0),
         (.46, -3.10, 3.84, 0, 0), (-.46, -3.10, 3.84, 0, 0), (-1.32, -2.88, 4.40, 4.94, 0), (-2.63, -1.77, 3.78, 4.48, 0), (-3.14, -.44, 4.30, 4.95, 0), (-3.17, .06, 4.30, 5.0, 0), (-2.90, 1.28, 3.75, 4.42, 0)]
MOVING = lambda q: abs(q[0]) < CW and q[1] < 0               # these stand on the gate halves


def fissure():
    """The crack in the floor of the cleft: dark when the gate is shut, it tears open with it."""
    K.part("maw", (0, -1.4, -.27)); K.aside.add("maw")
    up = (0, 0, .17)
    K.key("door", "maw", (0, dict(size=(.05, .3, 1))), (.35, dict(move=up, size=(.25, .8, 1))), (.9, dict(move=up)))
    C_ = [(-.10, .85), (.16, .35), (-.14, -.25), (.12, -.85), (-.20, -1.45), (.10, -2.0), (-.12, -2.65), (.14, -3.2), (.02, -3.75)]
    w = [.02, .15, .24, .20, .30, .22, .25, .13, .01]
    with K.on("maw"):
        for e, z, mat in ((.10, -.29, "dark"), (0, -.27, "rift"), (-.13, -.255, "glow")):   # scorched edge, fire, white-hot heart
            K.prism([(x - max(.01, q + e), y) for (x, y), q in zip(C_, w)] + [(x + max(.01, q * .8 + e), y - .12) for (x, y), q in list(zip(C_, w))[::-1]], z, z + .03, mat, 0)
        for i, (dx, dy, q) in ((1, (-.95, .30, .10)), (2, (1.10, .10, .13)), (3, (-1.20, -.25, .12)), (4, (1.25, -.35, .12)), (5, (-1.05, .20, .12)), (6, (1.0, -.45, .10))):
            x, y = C_[i]
            m = (x + dx * .5, y + dy * .5 + .14)
            K.prism([(x, y - q), (m[0], m[1] - q * .7), (x + dx, y + dy), (m[0], m[1] + q * .7), (x, y + q)], -.262 + .002 * i, -.232 + .002 * i, "rift", 0)


def post(x, y, top, tip, sk):
    """Slant-topped plank with its spear."""
    o = Vector((x, y, 0)).normalized()
    q = Vector((math.copysign(1, x), math.copysign(1, y), 0)).normalized()
    t = Vector((-o.y, o.x, 0))
    t = t if t.dot(q) > 0 else -t                          # the slant falls towards the corner pole
    w, zl = .25, top - .24
    with K.at(T(x, y, 0), Matrix((t, Vector((0, 0, 1)).cross(t), Vector((0, 0, 1)))).transposed().to_4x4()):
        with K.at(rx(90)):
            K.prism([(-w / 2, 1.62), (w / 2, 1.62), (w / 2, zl), (-w / 2, top)], -.085, .085, "gold", .025)
            K.sweep([(-w / 2 - .05, top + .05, 0), (w / 2 + .13, zl - .11, 0)], [(-.10, -.02), (.10, -.02), (.10, .035), (-.10, .035)], "gold")   # lid that hangs over
            for s in (1, -1):
                for u, z0, l in ((-.05, .30, .9), (.06, .62, .7)):
                    K.box((u, 2.1 + (top - 2.1) * z0, s * .085), (.014, l * (top - 2.2) * .5, .02), "rust", 0)
            C.studs(K, [(0, 2.28, .10), (0, zl - .10, .085)], .035, "dark")
        K.box((0, 0, 2.42), (w * 1.12, .22, .10), "dark", .02)
        K.box((0, 0, 2.06), (.42, .34, .16), "mound", .06)
    if tip:
        p = Vector((x, y, 0)) + o * .13
        lance(K, p + Vector((0, 0, 2.3)), p + Vector((0, 0, tip)), .042, .42)
        K.box(tuple(p - o * .02 + Vector((0, 0, zl - .30))), (.14, .14, .09), "dark", 0, rz(degrees(atan2(o.y, o.x))))
        if sk:
            C.skull(K, p + Vector((0, 0, tip - .50)), .32, (-.55, -.8, 0), "oldbone")


def palisade():
    """The fixed planks; chains across the four corners under the impaled ones."""
    for q in POSTS:
        if not MOVING(q):
            with one(K):
                post(*q)
    # back corners: chain from post to post, sagging to the foot of the pole; front corners: from the post down to the lip
    for s in (1, -1):
        C.chain(K, [(s * 1.60, 2.72, 3.42), (s * 1.64, 2.68, 3.06), (s * 1.76, 2.56, 2.72), (s * 1.98, 2.32, 2.42), (s * 2.20, 2.08, 2.33), (s * 2.40, 1.86, 2.42), (s * 2.60, 1.62, 2.70), (s * 2.71, 1.50, 3.05), (s * 2.76, 1.46, 3.42)], .19, "blackiron", .20)
        C.chain(K, [(s * 2.52, -1.88, 3.44), (s * 2.42, -2.00, 3.05), (s * 2.28, -2.18, 2.74), (s * 2.14, -2.40, 2.50), (s * 2.04, -2.60, 2.14)], .19, "blackiron", .20)
        for x, y, z in ((s * 1.58, 2.74, 3.42), (s * 2.78, 1.44, 3.42), (s * 2.54, -1.86, 3.45)):
            K.box((x, y, z), (.13, .13, .13), "blackiron", .02)
    with K.at(T(-2.95, 1.22, 3.86), rz(-60), rx(68), scale(1.05)):   # remains slung over the planks
        torso(K, ((-.42, .05, .05), (.40, -.10, -.22)), rag=False, tilt=30, tris=760)
    with K.at(T(3.14, -.42, 4.28), rz(80), rx(70), scale(1.05)):
        torso(K, ((-.40, -.10, -.18), (.44, .0, .08)), rag=False, tilt=-30, tris=760)


def corner_poles():
    for x, y, ang, arms, t in ((-3.28, -3.38, -45, ((-.30, -.06, -.12), None), 15), (3.40, -3.06, 50, (None, (.30, -.10, -.22)), -20), (-3.30, 3.24, -130, ((-.26, -.1, -.3), (.30, -.05, -.2)), 10), (3.36, 3.40, 135, (None, (.34, .0, .0)), 0)):
        z0 = .55
        o = Vector((x, y, 0)).normalized()
        plank(K, (x, y, z0 - .45), (x, y, 1.80), .30, .24, up=(-o.y, o.x, 0), cut=.22, seed=int(x * 7 + 40))
        with K.at(T(x, y, 1.35), rz(degrees(atan2(o.y, o.x)))):
            K.box((0, 0, 0), (.30, .36, .10), "dark", .025)
        lance(K, (x, y, 1.5), (x, y, 4.78), .05, .42, pole="rust")
        with K.at(T(x, y, 3.95) , rz(ang), rx(8), scale(.98)):
            torso(K, arms, tilt=t, tris=760)


WC = Vector((0, -3.45, 5.52))


def gallows():
    """Two tall posts left and right of the gate and the beam that carries the wheel."""
    for s in (1, -1):
        with one(K):
            K.box((s * 2.07, -3.45, 3.45), (.30, .28, 4.9), "slate", .05)
            for z in (2.0, 3.0, 4.0, 4.9):
                K.box((s * 2.07, -3.45, z), (.35, .33, .09), "iron", .02)
            K.box((s * 2.07, -3.45, 5.93), (.40, .38, .12), "gold", 0)
            lance(K, (s * 2.07, -3.45, 5.9), (s * 2.07, -3.45, 6.72), .05, .44)
            K.box((s * 2.07, -3.45, 1.50), (.52, .50, .34), "mound", .08)
            C.skull(K, (s * 2.07, -3.66, 4.45), .34, (0, -1, .2), "oldbone")


def beam():
    K.box((0, -3.20, WC.z), (4.3, .18, .26), "slate", .04)
    for x in (-1.55, 1.55):
        K.box((x, -3.20, WC.z), (.12, .22, .31), "iron", 0)
    for s in (1, -1):
        K.tube([(s * 2.02, -3.24, 4.72), (s * 1.50, -3.20, WC.z - .06)], .06, "iron", 5)


def wheel():
    """The great wheel: eight-spoked, gold rim, open star points, remains bound to its inner side."""
    c = WC
    with K.at(T(*c), rx(90)):
        n = 12
        K.revolve([(.98, -.09), (.98, .09), (.94, .13), (.80, .13), (.75, .08), (.75, -.08), (.80, -.13), (.94, -.13), (.98, -.09)], "gold", n, start=15, caps=False)
        for M in radial(n, 0):
            with K.at(M):
                for s in (1, -1):
                    C.studs(K, [(.87, 0, s * .13)], .035, "dark", (0, 0, s))
        for k, M in enumerate(radial(4, 0)):                  # crossed beams
            with K.at(rz(45 * k)):
                K.box((0, 0, -.02 + .02 * k), (1.62, .27 if k % 2 else .32, .13), "iron", .03)
                for x in (-.58, .58):
                    K.box((x, 0, .055 + .01 * k), (.10, .30, .05), "dark", .012)
        K.revolve([(.24, -.10), (.24, .12), (.18, .17), (.004, .17)], "iron", 8)
        for M in radial(8, 90):                               # open points
            with K.at(M):
                V = [(1.13, -.22), (1.38, 0), (1.13, .22)]
                for y in (-.16, .16):
                    K.tube([(.94, y * .8, 0), (1.18, y, 0)], .022, "dark", 5)
                K.sweep([(x, y, 0) for x, y in V], [(-.034, -.04), (.034, -.04), (.034, .04), (-.034, .04)], "gold")
                C.thorn(K, (1.32, 0, 0), (1, 0, 0), .13, .05, "gold", "gold", 5)
    K.cyl((0, -3.45, c.z), (0, -3.04, c.z), .13, "dark", n=7)
    with K.at(T(0, -2.99, c.z - .02), rz(180), scale(1.12)):
        torso(K, ((-.62, .10, .38), (.62, .10, .38)), tris=1000, legs=True, tilt=15)


def fences():
    zz = lambda x, y: 1.0 - (math.hypot(x, y) - 3.9) * .55
    for a, b in (((-2.55, 3.77), (-1.41, 4.39)), ((-.82, 4.72), (.66, 4.66)), ((1.78, 4.51), (2.89, 3.90)), ((3.76, 2.92), (4.40, 1.92)), ((4.64, .72), (4.62, -.60)), ((4.36, -1.79), (3.76, -3.0)),
                 ((3.10, -3.75), (2.12, -4.42)), ((-2.05, -4.32), (-3.02, -3.74)), ((-4.50, -1.72), (-3.74, -2.80)), ((-4.64, -.60), (-4.62, .75)), ((-4.50, 1.92), (-3.86, 3.0))):
        z = max(.40, zz((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) + .30
        fence(K, (*a, z), (*b, z), 3, .52, .16, .13, .034, .30, .62)


def slope_remains():
    """Two armless ones that crawled up the slope, each with its trail."""
    for (x, y, z), turn, tilt in (((-3.84, 1.12, 1.12), -106, 20), ((-1.15, 3.80, 1.10), 197, -20)):
        o = Vector((x, y, 0)).normalized()
        with K.at(T(x, y, z), rz(turn), rx(-28), scale(.76)):
            torso(K, (None, None), rag=False, tilt=tilt, tris=680)
        K.tube([(x + o.x * d, y + o.y * d, h) for d, h in ((.10, z - .30), (.40, .72), (.80, .44), (1.15, .24))], [.075, .06, .05, .02], "gut", 6, 9)


def lane():
    """Is the way out free when the door is open? Every surface is sampled where the last key of "door" puts it."""
    end = {b: keys[-1] for b, (keys, _) in K.stages["door"].items()}

    def move(b, p):
        if b in end:
            _s, m, t, a, z = end[b]
            o = K.movers[b]["pivot"]
            q = p - o
            p = o + m + Matrix.Rotation(radians(t), 3, a) @ Vector((q.x * z.x, q.y * z.y, q.z * z.z))
        return move(K.childs[b], p) if b in K.childs else p
    hit, top, side = {}, {}, (9, None, None)
    for f in K.bm.faces:
        b = K.bones[f.verts[0][K.lay]]
        V = [move(b, v.co) for v in f.verts]
        for i in range(1, len(V) - 1):
            a, u, w = V[0], V[i] - V[0], V[i + 1] - V[0]
            n = max(1, int(max(u.length, w.length, (u - w).length) / .12))
            for j in range(n + 1):
                for k in range(n + 1 - j):
                    p = a + u * (j / n) + w * (k / n)
                    if -5.6 < p.y < .95 and FL + .1 < p.z < FL + 3.9 and abs(p.x) < side[0]:
                        side = (abs(p.x), b, [round(q, 2) for q in p])
                    if abs(p.x) < 1.53 and -8.8 < p.y < .95 and p.z < FL + 3.9:
                        if p.z > -.045:
                            h = hit.setdefault(b, [p.copy(), p.copy(), 0]); h[2] += 1
                            for q in range(3):
                                h[0][q], h[1][q] = min(h[0][q], p[q]), max(h[1][q], p[q])
                        elif p.z > -.3:
                            g = round(p.y); top[g] = max(top.get(g, -9), p.z)
    print("NEW lane:", {b: ([round(x, 2) for x in lo], [round(x, 2) for x in hi], n) for b, (lo, hi, n) in hit.items()} or "free")
    print("NEW free half width:", side)
    print("NEW floor at y:", {k: round(v, 2) for k, v in sorted(top.items())})


# ---- put together: first the clip "door" and its joints, then everything in the order it goes up ------------------------
for n, s in SIDES:
    K.door(f"gate{n}", (0, 0, 0), move=(0, 0, .10), turn=s * 38.5, at=(0, 1))
    K.door(f"leaf{n}", (s * CW, 0, 1.46), turn=s * 98, axis=(0, 1, 0), at=(.08, .9))
K.door("ringup", (0, 2.02, 1.70), turn=-84, axis=(1, 0, 0), at=(0, .8))
K.mover("ring", (0, 0, 1.6), (0, 0, 1), turns=1, seconds=60)
K.under("ring", "ringup")
LIGHTS(K, "embers", .94)
with pieces(K, "mound", 0, .24, sink=3.0, dur=.24):
    ground()
with lamps(K, "embers"), pieces(K, "cleft", .16, .30, sink=2.2, dur=.14):
    cleft()
with pieces(K, "way", .20, .36, lambda c: int(-c.y / .66), sink=1.1, dur=.07, order=lambda c, p: c):
    causeway()
with pieces(K, "floor", .30, .42, lambda c: "b" if abs(c.x) < CW else c.x > 0, sink=3.4, dur=.10, order=lambda c, p: str(c)):
    floor()
for n, s in SIDES:
    with rise(K, f"leaf{n}", .36, .46, 3.2, new=False):
        pass
    with rise(K, f"gate{n}", .42 + .03 * (s > 0), .54 + .03 * (s > 0), 3.4, new=False):
        gate(n, s)
with put(K, "ringup", .48, .55, move=(0, 0, 3.0), new=False), K.on("ring"):
    ring()
fire()
fissure()
with pieces(K, "gallows", .54, .64, lambda c: c.x > 0, out=.3, up=2.5, dur=.06):
    gallows()
with pieces(K, "beam", .63, .68, out=0, up=1.5):
    beam()
with put(K, "wheel", .68, .75, WC, move=(0, -.6, 1.6)):
    wheel()
K.key("work", "wheel", (0, {}), (6, dict(turn=360, axis=(0, 1, 0))), ease=False)
for n, s in SIDES:                                            # the planks on the gate halves
    for i, q in enumerate(q for q in POSTS if MOVING(q) and q[0] * s > 0):
        with put(K, f"stake{n}{i}", .58 + .05 * i, .63 + .05 * i, (q[0], q[1], 2), move=(0, -.5, 1.6)):
            post(*q)
        K.under(f"stake{n}{i}", f"gate{n}"); K.aside.add(f"stake{n}{i}")
K.aside |= {"gatel", "gater", "leafl", "leafr", "ring"}      # baked apart, or the inside of the cleft comes out black
with pieces(K, "stake", .56, .78, sectors(36), out=.6, up=1.6, dur=.05):
    palisade()
with pieces(K, "pole", .74, .86, sectors(4, start=45), out=.5, up=2.0, dur=.05):
    corner_poles()
with pieces(K, "fence", .78, .92, sectors(24), out=.7, up=1.2, dur=.04):
    fences()
with pieces(K, "rest", .86, .94, sectors(12), sink=2.2, dur=.06):
    slope_remains(); slope_guts()
show_tally(K, count)
by = {}
for f in K.bm.faces:
    by[K.bones[f.verts[0][K.lay]]] = by.get(K.bones[f.verts[0][K.lay]], 0) + len(f.verts) - 2
print("NEW by part:", sorted(by.items(), key=lambda q: -q[1])[:30])
lane()
finish(K, tris=(2000, 42900))
