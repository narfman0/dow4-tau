"""T'au listening post, tier 3."""
from post_tau import *

K = Kit("tau", "bld_listening_post_3")
mats(K, (184, 131, 66), white=(158, 158, 156))
post_base(K, 3)
post_rail(K)
K.finish(tris=(2000, 40000))
