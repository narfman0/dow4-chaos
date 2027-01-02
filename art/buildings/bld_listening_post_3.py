"""Chaos listening post, tier 3: the tier 2 core on an armoured skirt with a spiked rampart, rotary cannon and two magazines."""
from common_chaos_post import *
from staged import *

LIT |= {"red", "star"}
K = SKit("chaos", "bld_listening_post_3")
C.LOW = True
materials(K, 2.2, .78)
fires(K, k=2.2)
count = watch(K, globals())
YAW, PITCH = "bone_turret_horiz", "bone_turret_vert"
LIGHTS(K, "lamp", .92)
with steps(K, "heart", .0, .10, sink=2.3, dur=.10):
    skirt_heart(K)
K.aside.add("piece_heart0")                                  # baked by itself: inside the plates it would be black
with steps(K, "skirt", .07, .32, out=1.3, up=1.0, dur=.04, tilt=10):
    skirt(K)
with steps(K, "core", .28, .37, sink=3.7, dur=.09):
    core_body(K, False)
with lamps(K, "lamp"), steps(K, "plate", .35, .64, out=.9, up=1.5, dur=.04, tilt=10):
    tier12(K, 3)
with steps(K, "pillar", .62, .73, out=1.5, up=1.2, dur=.04):
    pillar(K); rear_trophy(K)
put(K, YAW, .71, .78, move=(0, 0, 2.2), new=False)
with K.on(YAW):
    ringmount(K); cradle(K)
with put(K, "magazine", .77, .82, (.97, .68, 3.99), move=(1.1, .8, 1.6)):
    ammo_box(K, (.53, .93)); ammo_box(K, (1.41, .43))
put(K, PITCH, .80, .86, move=(0, -1.5, 1.2), new=False)
with K.on(PITCH):
    gunbody(K, skull=True)
put(K, "level_3_cannon", .84, .89, move=(0, -1.8, 0), new=False)
with K.on("level_3_cannon"):                                # child of the pitch bone, moves in the fire clip
    cannon(K)
with grow(K, "feed", .87, .92, (.12, .92, 4.24)):
    belt(K, 3)
K.under("magazine", YAW); K.under("feed", YAW)
em_eyes(K); em_well(K); em_skirt(K); em_gun(K)
show_tally(K, count)
apart(K)
finish(K, tris=(2000, 40000))
