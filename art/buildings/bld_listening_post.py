"""T'au listening post, tier 1."""
from post_tau import *

K = Kit("tau", "bld_listening_post")
mats(K, (184, 131, 66), white=(158, 158, 156))
post_base(K, 1)
K.finish(tris=(2000, 30000))
