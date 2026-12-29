"""thin.py -- <in dir> <out dir> [faces] [name=faces ...]: lighter copies of the print files (same place, same names); every later step reads these"""
import bpy, os, sys, glob
a = sys.argv[sys.argv.index("--") + 1:]; cap = int(a[2]) if len(a) > 2 else 300000; own = dict(x.split("=") for x in a[3:]); os.makedirs(a[1], exist_ok=True)
for f in sorted(glob.glob(a[0] + "/*.stl")):
    n = os.path.basename(f)[:-4]; g = f"{a[1]}/{n}.stl"
    if os.path.exists(g): continue
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.stl_import(filepath=f); o = bpy.context.object; k = len(o.data.polygons); c = int(own.get(n, cap))
    if k > c: m = o.modifiers.new("d", "DECIMATE"); m.ratio = c / k; bpy.ops.object.modifier_apply(modifier="d")
    bpy.ops.wm.stl_export(filepath=g); print("PART", n, k, "->", len(o.data.polygons), flush=True)
