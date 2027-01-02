"""Chaos listening post, tier 2: armoured core through the crate, gun ring with a daemon-mouthed bolter, magazine and feed."""
from common_chaos_post import *
from staged import *

LIT |= {"red", "star"}
K = SKit("chaos", "bld_listening_post_2")
materials(K, 2.4, .85)
fires(K, k=2.4)
count = watch(K, globals())
YAW, PITCH = "bone_turret_horiz", "bone_turret_vert"
LIGHTS(K, "lamp", .92)
with steps(K, "core", .0, .12, sink=3.3, dur=.12):
    core_body(K)
with lamps(K, "lamp"), steps(K, "plate", .11, .67, out=1.0, up=1.3, dur=.04, tilt=10):
    tier12(K, 2)
put(K, YAW, .66, .74, move=(0, 0, 2.2), new=False)
with K.on(YAW):
    ringmount(K); cradle(K)
with put(K, "magazine", .73, .79, (.485, .925, 3.99), move=(.5, .9, 1.8)):
    ammo_box(K)
put(K, PITCH, .78, .84, move=(0, -1.5, 1.2), new=False)
with K.on(PITCH):
    gunbody(K)
put(K, "level_2_gun", .83, .88, move=(0, -1.6, 0), new=False)
with K.on("level_2_gun"):                                   # child of the pitch bone, recoils in the fire clip
    bolter(K)
with grow(K, "feed", .86, .92, (.12, .92, 4.22)):
    belt(K, 2)
K.under("magazine", YAW); K.under("feed", YAW)
em_eyes(K); em_well(K); em_front(K); em_gun(K)
show_tally(K, count)
apart(K)
finish(K, tris=(2000, 35000))
