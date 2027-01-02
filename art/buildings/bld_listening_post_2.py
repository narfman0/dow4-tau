"""T'au listening post, tier 2."""
from post_tau import *

K = Kit("tau", "bld_listening_post_2")
mats(K, (184, 131, 66), white=(158, 158, 156))
post_base(K, 2)
post_guns(K)
K.finish(tris=(2000, 35000))
