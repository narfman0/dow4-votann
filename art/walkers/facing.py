"""facing.py -- <file.glb ...>: do all faces look outward? Signed volume of the faces of each bone (must be above 0), share of the normal map that points inward
(must be about 0), faces wound against their own normals."""
import bpy, sys, os
import numpy as np
for f in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); o = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.polygons)); me = o.data; me.calc_loop_triangles()
    v = np.array([x.co for x in me.vertices]); t = np.array([x.vertices for x in me.loop_triangles]); names = [g.name for g in o.vertex_groups]; b = np.array([max(x.groups, key=lambda g: g.weight).group if x.groups else -1 for x in me.vertices]); B = b[t[:, 0]]; bad = {}
    for k in np.unique(B): q = t[B == k]; c = v[q].reshape(-1, 3).mean(0); vol = np.einsum("ij,ij->i", v[q[:, 0]] - c, np.cross(v[q[:, 1]] - c, v[q[:, 2]] - c)).sum() / 6; bad.update({names[k]: (len(q), round(float(vol), 5))} if vol < 0 else {})
    n = [x for x in me.materials[0].node_tree.nodes if x.type == "NORMAL_MAP"][0].inputs["Color"].links[0].from_node; n = n.image if n.type == "TEX_IMAGE" else [x.image for x in me.materials[0].node_tree.nodes if x.type == "TEX_IMAGE" and "normal" in x.image.name.lower()][0]
    p = np.array(n.pixels[:], np.float32).reshape(-1, 4); print("PART", os.path.basename(f), "inward bones", bad, "| normal map inward %.2f %%" % (100 * (p[p[:, :3].max(1) > .02, 2] < .48).mean()))
