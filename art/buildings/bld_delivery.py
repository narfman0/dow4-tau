"""T'au delivery: the transport of bld_vehicle, landed."""
from ship_tau import *

K = Kit("tau", "bld_delivery")
mats(K, (186, 136, 76), scale=2.2, white=(158, 158, 158), blue=(18, 74, 158), cyan=(66, 142, 205), glow=.7)
with K.at(T(.894, -3.113, -.943), rz(22.88)):
    ship(K, 3.3)
K.finish(tris=(2000, 25000))
