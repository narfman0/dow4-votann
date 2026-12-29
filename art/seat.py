"""seat.py -- <model> [faces]: the parts of a kit put together as the table in kits.py says -> <KITS>/seated/<model>/<part>.stl, thinned.
Look at the result with grid.py before any fit. Prints each part's box."""
import bpy, os, sys, math
import numpy as np
from mathutils import Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); D = os.environ.get("KITS", os.path.expanduser("~/.cache/votann"))
import kits  # noqa: E402
A = sys.argv[sys.argv.index("--") + 1:]; name = A[0]; cap = int(A[1]) if len(A) > 1 else 60000; out = f"{D}/seated/{name}"; os.makedirs(out, exist_ok=True)
for f in os.listdir(out): os.remove(f"{out}/{f}")
for n, part in kits.KITS[name]["parts"].items():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.stl_import(filepath=f"{D}/kits/{part['file']}"); o = bpy.context.object; o.matrix_world = Matrix.Identity(4)
    if len(o.data.polygons) > cap: m = o.modifiers.new("d", "DECIMATE"); m.ratio = cap / len(o.data.polygons); bpy.ops.object.modifier_apply(modifier="d")
    a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", a); a = kits.place(a.reshape(-1, 3), part); o.data.vertices.foreach_set("co", a.ravel())
    if part.get("mir"): o.data.flip_normals()
    o.data.update(); bpy.ops.wm.stl_export(filepath=f"{out}/{n}.stl"); print("PART", n, "lo", a.min(0).round(1).tolist(), "hi", a.max(0).round(1).tolist())
