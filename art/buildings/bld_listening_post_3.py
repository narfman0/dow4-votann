"""Prospect Marker, tier 3."""
from post_votann import *

K = VKit("bld_listening_post_3", like="bld_listening_post", tall=10.5 / 6.5)
post(K, 3)
K.finish(tris=(2000, 40000))
