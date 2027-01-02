"""T'au gun turret: plasma variant."""
from common_tau import *

K = Kit("tau", "bld_turret_plasma")
mats(K, (196, 152, 92), white=(170, 170, 167))
turret_base(K)
turret_head(K)
count(K, "body")
for side in "lr":
    plasma_rifle(K, side)
count(K, "guns")
K.finish(tris=(2000, 25000))
