"""footspeed.py -- : ground speed (m/s in the game) at which the feet of every walking model's move clips do not slide, for "moveSpeed" """
import bpy, json, os, re
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = json.load(open(R + "/pack/mapping.json"))["models"]
for n, e in M.items():
    f = f"{R}/out/glb/{e.get('source', n)}.glb"
    if n.startswith("bld") or not os.path.exists(f) or not e["source"].startswith("kit_") or not e.get("move"): continue
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); sc = bpy.context.scene; arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
    arm.data.pose_position = "REST"; bpy.context.view_layer.update(); z = [(o.matrix_world @ v.co).z for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Ico") for v in o.data.vertices]; k = e["height"] / (max(z) - min(z)); arm.data.pose_position = "POSE"
    feet = [b.name for b in arm.pose.bones if re.search(r"foot|ankle", b.name, re.I) and not re.search(r"toe|nub|step|sfx|ik|marker", b.name, re.I)][:2]; out = []
    for c in e["move"] + e.get("run", []):
        a = bpy.data.actions[c]; arm.animation_data_create(); arm.animation_data.action = a
        if a.slots: arm.animation_data.action_slot = a.slots[0]
        f0, f1 = [int(x) for x in a.frame_range]; P = {b: [] for b in feet}
        for t in range(f0, f1 + 1):
            sc.frame_set(t)
            for b in feet: P[b].append(np.array(arm.matrix_world @ arm.pose.bones[b].head))
        s = []
        for b in feet:
            p = np.array(P[b]); v = np.diff(p[:, 1]) * sc.render.fps * k; low = p[:-1, 2] < p[:, 2].min() + .12 * np.ptp(p[:, 2]) + .02; s.append(float(np.median(v[low])))
        out.append((c, [round(x, 2) for x in s]))
    print("PART", n, "scale %.2f" % k, feet, out)
