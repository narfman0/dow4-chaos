"""Chaos listening post, tier 1: spiked crate with the ribbed eye on both flanks and the machine pack on its back."""
from common_chaos_post import *
from staged import *

LIT |= {"red", "star"}
K = SKit("chaos", "bld_listening_post")
materials(K, 2.6, .95)
fires(K, k=2.6)
count = watch(K, globals())
LIGHTS(K, "lamp", .92)
with steps(K, "body", .0, .13, sink=1.9, dur=.13):
    crate_body(K)
with lamps(K, "lamp"), steps(K, "plate", .12, .91, out=1.0, up=1.1, dur=.045, tilt=12):
    crate(K)
em_crate(K); em_eyes(K)
show_tally(K, count)
apart(K)
finish(K, tris=(2000, 30000))
