"""joints.py -- <rig.glb>: every bone's head in the rest pose, its parent, and how many vertices of each mesh hang on it"""
import bpy, sys
import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[sys.argv.index("--") + 1])
arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]; n = {}
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("Ico"): continue
    for v in o.data.vertices:
        g = max(v.groups, key=lambda g: g.weight, default=None)
        if g: k = (o.vertex_groups[g.group].name, o.name); n[k] = n.get(k, 0) + 1
for b in arm.data.bones: print("PART", b.name.ljust(30), str((b.parent.name if b.parent else "-")).ljust(26), [round(x, 3) for x in arm.matrix_world @ b.head_local], {k[1]: c for k, c in n.items() if k[0] == b.name} or "")
for a in bpy.data.actions: print("PART clip", a.name, [int(x) for x in a.frame_range], "fps", bpy.context.scene.render.fps)
