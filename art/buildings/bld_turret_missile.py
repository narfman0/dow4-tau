"""T'au gun turret: missile variant."""
from common_tau import *

K = Kit("tau", "bld_turret_missile")
mats(K, (196, 152, 92), white=(170, 170, 167))
turret_base(K)
turret_head(K)
count(K, "body")
for side in "lr":
    missile_pod(K, side)
count(K, "guns")
K.finish(tris=(2000, 25000))
