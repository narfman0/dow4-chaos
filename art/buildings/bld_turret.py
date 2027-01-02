"""Chaos turret: bunker with a turning cupola and two daemon-mouthed heavy guns."""
from common_chaos_turret import *
from staged import *

K = SKit("chaos", "bld_turret")
materials(K, 2.6, .80)
fires(K, k=2.6)
count = watch(K, globals())
YAW = "emplacement_turret"
with pieces(K, "heart", .0, .10, sink=1.2, dur=.10):
    heart(K)
K.aside.add("piece_heart0")                                  # baked by itself: inside the plates it would be black
with steps(K, "base", .09, .60, out=1.1, up=1.0, dur=.045, tilt=14):
    bunker(K)
put(K, YAW, .59, .68, move=(0, 0, 2.2), new=False)
with K.on(YAW):
    body(K)
put(K, "aim_vert_main", .67, .73, move=(0, -1.0, .5), new=False)
with K.on("aim_vert_main"):
    collar(K)
put(K, "emplacement_gun_housing", .73, .81, move=(0, -1.8, .7), new=False)
with K.on("emplacement_gun_housing"):                       # child of aim_vert_main, slides back in the fire clip
    gun(K)
with put(K, "cupola", .81, .89, (0, .19, 1.52), move=(0, 0, 1.8), turn=90, axis=(0, 0, 1)):
    cupola(K)
K.under("cupola", YAW)
embers(K, YAW)
show_tally(K, count)
apart(K)
finish(K, tris=(3000, 30000))
