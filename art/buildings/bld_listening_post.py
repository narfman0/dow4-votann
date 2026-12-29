"""Prospect Marker, tier 1."""
from post_votann import *

K = VKit("bld_listening_post")
post(K, 1)
K.finish(tris=(2000, 30000))
