"""Prospect Marker, tier 2."""
from post_votann import *

K = VKit("bld_listening_post_2", like="bld_listening_post", tall=8.5 / 6.5)
post(K, 2)
K.finish(tris=(2000, 35000))
