"""T'au gun turret: burst cannons."""
from common_tau import *

K = Kit("tau", "bld_turret")
mats(K, (196, 152, 92), white=(170, 170, 167))
turret_base(K)
count(K, "base")
turret_head(K)
count(K, "head")
for side in "lr":
    burst_cannon(K, side)
count(K, "guns")
K.finish(tris=(5000, 25000))
