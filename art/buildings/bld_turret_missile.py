"""Chaos missile turret: the turret with two armoured missile tubes on the flanks of the cupola."""
from common_chaos_turret import *
from staged import *

C.LOW = True

K = SKit("chaos", "bld_turret_missile")
materials(K, 2.6, .80)
fires(K, k=2.6)
count = watch(K, globals())
YAW = "emplacement_turret"
with pieces(K, "heart", .0, .10, sink=1.2, dur=.10):
    heart(K)
K.aside.add("piece_heart0")                                  # baked by itself: inside the plates it would be black
with steps(K, "base", .09, .56, out=1.1, up=1.0, dur=.045, tilt=14):
    bunker(K)
put(K, YAW, .55, .63, move=(0, 0, 2.2), new=False)
with K.on(YAW):
    body(K, tubes=True)
put(K, "aim_vert_main", .62, .67, move=(0, -1.0, .5), new=False)
put(K, "emplacement_gun_housing", .67, .74, move=(0, -1.8, .7), new=False)
with K.at(T(0, -.06, 0)):                                    # this clip starts with the guns slightly run out
    with K.on("aim_vert_main"):
        collar(K)
    with K.on("emplacement_gun_housing"):
        gun(K)
put(K, "aim_vert_missle", .72, .76, move=(0, 0, 1.0), new=False)
with K.on("aim_vert_missle"):
    trunnion(K)
put(K, "missletubes", .76, .84, move=(0, .6, 1.6), new=False)
with K.on("missletubes"):
    pods(K)
with put(K, "cupola", .83, .90, (0, .19, 1.52), move=(0, 0, 1.8), turn=90, axis=(0, 0, 1)):
    cupola(K)
K.under("cupola", YAW)
embers(K, YAW)
show_tally(K, count)
apart(K)
finish(K, tris=(2000, 30000))
