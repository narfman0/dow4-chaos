"""Parts of the fortress tower: lean versions of the generator's and the node's legs, blade pylons, robed idols, hanging cages, masonry."""
import common_chaos as C
from common_chaos_power import *


def tower_mats(K, s, side_y, split):
    """stone = masonry courses wrapped round the big tower (axis at 0,0) and the two small ones (axes at y = +-side_y)."""
    def courses(n, l, c):
        c = nodes_mix(n, l, c, (66, 62, 60), 4.0 * s, .50, .64, .5, 12, .4, .8)
        co, sep = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ")
        l.new(co.outputs["Object"], sep.inputs[0])

        def m(op, a, b=None):
            q = n.new("ShaderNodeMath"); q.operation = op
            for i, v in enumerate((a, b)):
                if v is None:
                    continue
                if isinstance(v, (int, float)):
                    q.inputs[i].default_value = v
                else:
                    l.new(v, q.inputs[i])
            return q.outputs[0]
        x, y, z = sep.outputs
        cy = m("MULTIPLY", m("SIGN", y), m("MULTIPLY", m("GREATER_THAN", m("ABSOLUTE", y), split), side_y))
        u = m("MULTIPLY", m("ARCTAN2", m("SUBTRACT", y, cy), x), 1.35)
        v, b, t, x2 = n.new("ShaderNodeCombineXYZ"), n.new("ShaderNodeTexBrick"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMix")
        t.inputs["Scale"].default_value = 2.5; l.new(co.outputs["Object"], t.inputs["Vector"])
        l.new(m("ADD", u, m("MULTIPLY", t.outputs[0], .10)), v.inputs[0]); l.new(m("ADD", z, m("MULTIPLY", t.outputs[0], .10)), v.inputs[1])
        l.new(v.outputs[0], b.inputs["Vector"])
        for k, q in (("Scale", 1.0), ("Mortar Size", .034), ("Mortar Smooth", .3), ("Brick Width", .74), ("Row Height", .31), ("Bias", .0)):
            b.inputs[k].default_value = q
        b.inputs["Color1"].default_value, b.inputs["Color2"].default_value, b.inputs["Mortar"].default_value = (1, 1, 1, 1), (.50, .50, .50, 1), (.07, .07, .07, 1)
        x2.data_type = "RGBA"; x2.blend_type = "MULTIPLY"; x2.inputs[0].default_value = 1
        l.new(c, x2.inputs[6]); l.new(b.outputs["Color"], x2.inputs[7])
        return x2.outputs[2]
    K.mat("stone", (90, 87, 85), low=(74, 71, 69), high=(146, 141, 137), rough=.7, scale=1.4 * s, bump=.5, extra=courses)
    K.mat("block", (80, 76, 74), low=(56, 53, 51), high=(152, 147, 142), rough=.7, scale=1.6 * s, bump=.5, extra=lambda n, l, c: nodes_mix(n, l, c, (58, 52, 50), 2.6 * s, .5, .62, .7, 12, .4, .8))
    K.mat("blood", (96, 45, 44), low=(58, 26, 27), high=(176, 128, 118), rough=.5, scale=1.4 * s, extra=lambda n, l, c: nodes_mix(n, l, nodes_mix(n, l, c, (70, 58, 55), 1.7 * s, .50, .62, .75, 12, .6, .8), (136, 28, 32), 2.3 * s, .56, .64, .7, 10, 1.4, .7))
    K.mat("court", (76, 71, 68), low=(52, 48, 46), high=(150, 144, 138), rough=.65, scale=1.2 * s, extra=lambda n, l, c: nodes_mix(n, l, nodes_mix(n, l, c, (112, 34, 34), 1.3 * s, .57, .63, .75, 10, 1.6, .7), (50, 45, 43), 2.4 * s, .52, .62, .7, 12, .4, .8))
    K.mat("oldgold", (180, 131, 58), low=(116, 76, 34), high=(236, 192, 112), rough=.4, metal=.3, scale=1.5 * s, extra=lambda n, l, c: nodes_mix(n, l, c, (84, 58, 34), 2.4 * s, .54, .62, .7, 12, 1.0, .8))
    K.mat("idol", (114, 52, 41), low=(66, 24, 20), high=(214, 176, 138), rough=.42, metal=.15, scale=1.8 * s, extra=lambda n, l, c: nodes_mix(n, l, nodes_mix(n, l, c, (170, 122, 90), 1.7 * s, .53, .63, .75, 10, 1.2, .7), (78, 26, 22), 1.9 * s, .53, .63, .7, 10, 1.6, .7))
    K.mat("trimbone", (180, 146, 108), low=(112, 74, 54), high=(230, 206, 170), rough=.45, scale=2.4 * s)
    K.mat("cage", (172, 168, 164), low=(112, 106, 102), high=(232, 228, 224), rough=.45, metal=.25, scale=2.0 * s, extra=lambda n, l, c: nodes_mix(n, l, c, (98, 88, 82), 2.8 * s, .52, .63, .7, 12, .4, .8))


def nail(K, p, d, L, r, mat="gold", n=4):
    with K.at(aim(Vector(p), Vector(p) + Vector(d).normalized())):
        K.revolve([(r, -.03), (.004, L)], mat, n)


def gen_leg(K, lean=False):
    """Leg of the generator without its blade, 5.5 high, in the radial plane; lean = for the small towers."""
    w = .22
    with K.at(UP):
        K.prism([(.80, .1), (1.74, .1), (1.80, 2.3), (1.50, 4.35), (1.42, 4.9), (1.02, 5.38), (.72, 5.38), (.72, 4.7), (.80, 4.5)], -w, w, "iron", 0)
        K.prism([(.82, -.04), (1.96, -.04), (2.04, .50), (2.03, 1.2), (1.93, 2.22), (1.80, 2.34), (1.34, 2.06), (1.22, 1.52), (.82, 1.46)], -.31, .31, "iron", .0 if lean else .05)
        K.prism([(1.66, 4.26), (1.70, 4.52), (1.62, 4.88), (1.10, 5.52), (.68, 5.52), (.68, 5.16), (.96, 5.10), (1.30, 4.76), (1.36, 4.26)], -.29, .29, "iron", .0 if lean else .045)
        for i in range(0 if lean else 8):
            K.box((.78, 1.75 + i * .34, 0), (.10, .15, .28), "dark", 0)

    def flat(s):
        jag(K, [(.96, 1.58), (.96, 2.30), (1.06, 2.52), (.98, 2.74), (.98, 4.30), (.90, 4.60), (.90, 4.96)][(1 if lean else 0):], ((0, .5), (2, .2), (2, .8)) if lean else ((0, .5), (3, .12), (3, .48), (3, .84), (4, .5)), side=1, size=.20, w=.12)
        K.box((1.40, 3.3, 0), (.20, 1.0, .06), "dark", 0)
        K.box((1.40, 4.70, .06), (.24, .34, .05), "blood", 0, rz(20))
    mirror_sides(K, w, flat)

    def low(s):
        K.prism([(.92, .10), (1.62, .10), (1.62, 1.28), (.92, 1.28)], -.02, .035, "dark", 0)
        jag(K, [(.88, 1.38), (1.66, 1.38), (1.72, 1.98)], () if lean else ((0, .3), (0, .75)), side=1, size=.16, w=.13)
        with K.at(T(1.27, .72, .03)):
            K.revolve([(.23, -.02), (.21, .09), (.005, .09)] if lean else [(.21, -.02), (.21, .07), (.13, .07), (.12, .03, "dark"), (.005, .03, "dark")], "ash", 6 if lean else 8)
    mirror_sides(K, .31, low)
    a, b = Vector((1.815, 0, 2.30)), Vector((1.545, 0, 4.30))
    with K.at(aim(a, b, (1, 0, 0))):
        L = (b - a).length
        K.box((0, -.01, L / 2), (.30, .10, L), "dark", 0)
        for s in (1, -1):
            K.box((s * .19, .0, L / 2), (.09, .17, L), "gold", 0)
        m = 4 if lean else 6
        for i in range(m):
            nail(K, (0, .03, L * (i + .5) / m), (0, 1, .12), .30, .075)
    if lean:
        K.ball((2.02, 0, .92), (.09, .16, .18), "gold", 7, 5)
    else:
        C.skull(K, (2.04, 0, .92), .36, (1, 0, .05), "gold")
        for i in range(3):
            K.box((2.035, 0, .28 + i * .11), (.05, .26, .05), "dark", 0)
        K.box((1.99, 0, 1.70), (.08, .36, .60), "slate", .02, ry(-6))
    K.box((1.40, 0, 4.98), (.40, .40, .06), "blood", 0, ry(50))


def node_leg(K):
    """Kneed leg with the four white spikes, 5.5 high."""
    w = .22
    with K.at(UP):
        K.prism([(.50, 5.44), (1.42, 5.44), (2.74, 3.50), (2.76, 1.05), (2.42, .0), (1.60, .0), (1.60, 1.4), (1.76, 1.7), (1.80, 2.0), (1.78, 3.32), (1.06, 4.84), (.50, 4.84)], -w, w, "slate", .02)
        K.prism([(1.66, 5.18), (1.74, 5.24), (2.84, 3.66), (2.84, 3.48), (2.70, 3.48)], -.16, .16, "hide", .02)
        K.box((1.42, 5.14, 0), (.12, .72, .52), "gold", .02)
        K.box((1.02, 5.47, 0), (.62, .08, .26), "iron", .02)

    def flat(s):
        jag(K, [(.95, 4.92), (1.18, 4.92), (2.18, 3.34), (2.18, 2.06), (1.94, 1.84), (1.90, .9)], ((1, .25), (1, .72), (2, .12), (2, .62)), side=1, size=.19, w=.12)
        jag(K, [(1.50, 5.06), (2.64, 3.42)], ((0, .35), (0, .7)), side=-1, size=.13, w=.09)
        for d, m in ((0, "ash"), (.15, "gored")):
            for i in range(5):
                r = 1.50 + i * .24 + d * .5
                K.box((r, 4.18 - d + (.012 if i % 2 else -.012) - i * .012, .0), (.26, .045, .06) if i % 2 else (.18, .08, .04), m, 0)
        K.box((2.62, 1.64, 0), (.30, .74, .07), "gold", .02)
        for i in range(3):
            K.box((2.68, 1.44 + i * .20, .03), (.20, .08, .04), "dark", 0)
    mirror_sides(K, w, flat)
    K.box((2.76, 0, 3.42), (.12, .54, .15), "gold", .02)
    for i in range(4):
        C.skull(K, (2.80, 0, 3.10 - i * .275), .25, (1, 0, .05), "bone")
    K.box((2.75, 0, 1.64), (.11, .54, .74), "gold", .03)
    for i in range(3):
        K.box((2.80, 0, 1.44 + i * .20), (.05, .36, .08), "dark", 0)
    a, b = Vector((1.70, 0, 5.24)), Vector((2.80, 0, 3.66))
    n = Vector((1.58, 0, 1.10)).normalized()
    for u in (.02, .30, .59, .89):
        p = a.lerp(b, u)
        K.box(tuple(p), (.30, .30, .07), "iron", 0, ry(90 - degrees(atan2(n.z, n.x))))
        C.thorn(K, p, n, .74, .13, "steel", "dark", 4)


def pylon(K):
    """Free-standing dark fin with gold thorns, a hexagon bolt and the broad golden blade on its neck. x = radius from the middle of the building."""
    with K.at(UP):
        K.prism([(4.90, -.55), (5.98, -.55), (6.16, -.25), (6.10, .30), (5.92, .42), (4.86, .42), (4.78, .10)], -.38, .38, "iron", .07)
        K.box((5.45, -.42, 0), (.95, .16, .90), "blood", .03)
        K.prism([(4.86, .38), (5.98, .38), (5.62, 4.10), (5.42, 4.28), (4.98, 4.28), (4.94, 2.6)], -.13, .13, "block", .03)
        K.prism([(4.90, 4.24), (5.74, 4.24), (5.72, 4.42), (5.42, 5.18), (5.08, 5.18), (4.90, 4.44)], -.18, .18, "iron", .05)

    def flat(s):
        K.sweep([(5.90, .45, 0), (5.545, 4.05, 0)], [(-.07, -.04), (.07, -.04), (.07, .07), (-.07, .07)], "gold")
        K.sweep([(5.08, 2.7, 0), (5.10, 4.12, 0), (5.42, 4.12, 0)], [(-.06, -.03), (.06, -.03), (.06, .06), (-.06, .06)], "ash")
        K.prism([(4.84, .40), (5.62, .40), (5.62, .72), (5.28, 2.55), (4.98, 2.95), (4.92, 2.6)], -.03, .11, "iron", .03)      # shoulder plate
        for i in range(4):
            K.box((5.14, .95 + i * .16, .11), (.34, .06, .03), "dark", 0)
    mirror_sides(K, .13, flat)

    def foot(s):
        K.revolve([(.26, -.02), (.22, .10), (.004, .10)], "ash", 6)
    for s in (1, -1):
        with K.at(UP, scale(1, 1, s), T(5.42, .06, .38)):
            foot(s)
    K.box((5.80, 0, 2.2), (.10, .17, 3.5), "gold", 0, ry(-5.6))
    for i in range(7):
        z = .75 + i * .50
        nail(K, (5.95 - (z - .45) * .099, 0, z), (1, 0, .18), .56, .085, "gold", 4)
    # blade
    with K.at(UP):
        K.prism([(4.92, 5.05), (5.50, 4.98), (5.62, 6.80), (4.86, 6.86)], -.06, .06, "oldgold", .02)
        for s in (1, -1):
            K.prism([(5.02, 5.25), (5.38, 5.20), (5.46, 6.62), (5.02, 6.66)], *sorted((s * .04, s * .095)), "oldgold", .02)
            for u in range(3):
                K.box((5.22, 5.55 + u * .42, s * .095), (.46, .035, .03), "rust", 0, rz(28))
            K.box((5.22, 5.12, s * .08), (.40, .16, .08), "dark", 0)
    for z in (5.45, 5.95, 6.45):
        nail(K, (5.50 + (z - 5.02) * .06, 0, z), (1, 0, .1), .50, .075, "oldgold", 4)


def idol(K):
    """Robed warrior in heavy armour leaning on a long sword, 3.45 high, looking along -y; base at z 0."""
    P = [("limb", [(0, .02, .10), (0, .03, .80), (0, .02, 1.55), (0, 0, 2.05)], [.60, .47, .36, .36]),
         ("ball", (0, .0, 2.35), (.46, .33, .42)), ("ball", (0, .06, 2.62), (.40, .28, .24)), ("ball", (-.17, -.20, 2.45), (.20, .15, .19)), ("ball", (.17, -.20, 2.45), (.20, .15, .19)),
         ("limb", [(0, .22, .06), (0, .34, .9), (0, .28, 2.0)], [.60, .38, .30]),
         ("limb", [(-.24, -.30, .12), (-.20, -.22, .9), (-.13, -.18, 1.5)], [.17, .13, .10]), ("limb", [(.24, -.30, .12), (.20, -.22, .9), (.13, -.18, 1.5)], [.17, .13, .10])]
    for x in (-.40, -.13, .14, .41):                            # folds of the robe
        P.append(("limb", [(x * 1.1, .30 - abs(x) * .5, .05), (x * .8, .34 - abs(x) * .4, 1.0)], [.10, .07]))
    for s, el, ha in ((-1, (-.76, -.16, 1.92), (-.52, -.58, 1.72)), (1, (.74, -.20, 1.95), (.42, -.56, 1.72))):
        P += [("limb", [(s * .56, .02, 2.50), el, ha], [.19, .155, .125]), ("ball", ha, (.135, .13, .12)), ("ball", el, (.16, .16, .16))]
    K.organic(P, "idol", voxel=.055, tris=1500, smooth=2, bumps=.02, bump_size=.22)
    K.box((0, -.18, 1.98), (.66, .44, .15), "trimbone", .04)   # belt
    K.ball((0, -.44, 1.98), (.13, .06, .13), "trimbone", 8, 5)
    for s in (1, -1):                                          # shoulder plates with pale rims
        with K.at(T(s * .60, .0, 2.62), ry(s * 24)):
            K.ball((0, 0, -.02), (.40, .44, .36), "idol", 12, 6, half=True)
            K.ring((0, 0, -.02), .41, .06, "trimbone", n=14, ns=5)
            K.box((s * .30, 0, -.14), (.14, .56, .28), "idol", .05)
            K.box((s * .33, 0, -.28), (.13, .62, .07), "trimbone", .02)
    K.ring((0, -.02, 2.80), .25, .065, "trimbone", (0, -.25, 1), 14, 5)
    K.box((0, .40, 2.62), (.62, .30, .50), "idol", .08)         # back pack
    for s in (1, -1):
        K.ball((s * .38, .42, 2.86), (.17, .17, .17), "idol", 9, 6)
        K.ring((s * .38, .30, 2.90), .10, .03, "trimbone", (0, -1, .2), 8, 4)
    C.skull(K, (0, -.12, 3.10), .50, (.0, -1, -.35), "trimbone")
    K.revolve([(.16, 2.72), (.15, 2.98)], "idol", 8)
    # sword from the crossed hands down to the plinth
    a, b = Vector((-.50, -.68, 1.98)), Vector((.72, -.86, -.32))
    with K.at(aim(a, b, (0, -1, 0))):
        L = (b - a).length
        K.revolve([(.07, -.22), (.10, -.16), (.05, -.10), (.045, .30)], "trimbone", 7)
        K.box((0, 0, .33), (.50, .10, .10), "trimbone", .03)
        for s in (1, -1):
            K.box((s * .26, 0, .33), (.09, .12, .18), "trimbone", .02)
        K.loft([[(-.125 * q, 0, z), (0, -.045 * q, z), (.125 * q, 0, z), (0, .045 * q, z)] for z, q in ((.36, 1), (L - .35, .9), (L, .05))], "idol")
        for s in (1, -1):
            K.box((0, s * .042, .36 + (L - .9) / 2), (.05, .03, L - .9), "trimbone", 0)


def cage(K, hook_z, z1):
    """Hanging cage: chain from hook_z, cap at z1; about 1 wide and 2.1 high."""
    C.chain(K, [(0, 0, hook_z), (0, 0, z1 + .12)], .20, "dark", .2)
    n = 8
    K.revolve([(.06, z1 + .16, "dark"), (.10, z1 + .04, "dark"), (.14, z1 - .02), (.55, z1 - .36), (.56, z1 - .44), (.44, z1 - .48), (.02, z1 - .30)], "cage", n)
    lo = z1 - 1.75
    for z, r in ((z1 - .82, .485), (z1 - 1.18, .485), (z1 - 1.52, .45), (lo, .33)):
        K.revolve([(r + .035, z - .045), (r + .035, z + .045), (r - .035, z + .045), (r - .035, z - .045), (r + .035, z - .045)], "cage", n, caps=False)
    for M in radial(n, 18):
        with K.at(M):
            K.sweep([(.47, 0, z1 - .46), (.475, 0, z1 - 1.2), (.44, 0, z1 - 1.52), (.32, 0, lo - .02)], [(-.03, -.025), (.03, -.025), (.03, .025), (-.03, .025)], "iron", up=(1, 0, 0))
    K.revolve([(.004, lo - .34), (.10, lo - .16), (.33, lo - .03), (.33, lo + .02), (.01, lo + .02)], "dark", n)
    # what is left inside
    K.organic([("ball", (0, 0, z1 - 1.05), (.17, .13, .22)), ("limb", [(0, .02, z1 - 1.2), (.05, .05, z1 - 1.6)], [.10, .12]), ("limb", [(-.18, 0, z1 - .92), (-.40, -.12, z1 - 1.12), (-.62, -.16, z1 - .98)], [.065, .05, .04]),
               ("limb", [(.18, 0, z1 - .92), (.36, -.22, z1 - 1.25), (.56, -.30, z1 - 1.45)], [.065, .05, .04]), ("limb", [(.05, .0, z1 - 1.55), (.18, -.32, z1 - 1.58), (.24, -.42, z1 - 1.95)], [.08, .06, .045])], "corpse", voxel=.04, tris=380, smooth=2)
    C.skull(K, (0, -.04, z1 - .74), .28, (-.3, -.9, -.2), "bone")
