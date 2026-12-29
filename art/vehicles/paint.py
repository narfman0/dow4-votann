"""paint.py: PALETTE, SHARE and Zo of the infantry, read from ../kits.py, so vehicles always carry the same paints (rebuild them after a change there)"""
import os
import sys
import types
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kits.py"); _m = types.ModuleType("infantry_kits"); _s = open(_f).read().split("# every other group of models has its own table file")[0]
exec(compile(_s, _f, "exec"), _m.__dict__)          # without the other groups' tables, which import scripts of their own
PALETTE, SHARE, Zo = _m.PALETTE, _m.SHARE, _m.Zo
