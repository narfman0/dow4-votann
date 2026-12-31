"""build.py -- <steeljack|steeljack_gauntlet|steeljack_disintegrator> [--fast] [--shape]: pieces of sj_body.py -> game mesh, baked maps, own skeleton (one bone per piece, no
blends) -> <KITS>/walkers/<model>.blend and out/<model>.share.npy; anim.py makes clips and GLB from it. --shape stops after the mesh (for looks)."""
import bpy, bmesh, sys, os, math, time
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.environ.get("KITS", os.path.expanduser("~/.cache/votann")); t0 = time.time(); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import kits  # noqa: E402
def log(*a): print("PART", round(time.time() - t0), *a, flush=True)
ARG = sys.argv[sys.argv.index("--") + 1:]; NAME = ARG[0]; FAST = "--fast" in ARG; TEX = 512 if FAST else 2048
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
import sj_body  # noqa: E402
ARMS = {"steeljack": "guns", "steeljack_gauntlet": "fists", "steeljack_disintegrator": "beam"}[NAME]; P, J, MARKS = sj_body.body(ARMS); Z = kits.PALETTE; log(len(P), "pieces")
lin = lambda c: np.where(np.asarray(c) / 255 <= .04045, np.asarray(c) / 255 / 12.92, ((np.asarray(c) / 255 + .055) / 1.055) ** 2.4)


def mesh(name, v, f):
    m = bpy.data.meshes.new(name); m.vertices.add(len(v)); m.vertices.foreach_set("co", np.asarray(v, np.float32).ravel()); m.loops.add(3 * len(f)); m.loops.foreach_set("vertex_index", np.asarray(f, np.int32).ravel()); m.polygons.add(len(f)); m.polygons.foreach_set("loop_start", np.arange(0, 3 * len(f), 3, dtype=np.int32)); m.update(); m.validate(); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return o
def fine(v, f, L=.045):
    """large faces cut up: wear on the edges is a colour of points and would run across them"""
    bm = bmesh.new(); q = [bm.verts.new(p) for p in v]; bm.verts.index_update()
    for t in f:
        try: bm.faces.new([q[i] for i in t])
        except ValueError: pass
    for _ in range(6):
        e = [x for x in bm.edges if x.calc_length() > L]
        if not e: break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1); bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    bm.verts.index_update(); v = np.array([x.co for x in bm.verts]); f = np.array([[x.index for x in t.verts] for t in bm.faces]); bm.free(); return v, f


hi, low = {}, {}
for bone in dict.fromkeys(p["bone"] for p in P):
    V, F, C, k = [], [], [], 0; LV, LF, lk = [], [], 0
    for p in [p for p in P if p["bone"] == bone]:
        v, f = p["hi"]
        if p["shells"] is None: v, f = fine(v, f); names, z = [p["paint"]], np.zeros(len(v), int)
        else: names, z = p["paint"](v, p["shells"])
        val = lambda g: np.array([g(n) for n in names], np.float32).reshape(len(names), -1)[z]; C.append(np.concatenate([val(lambda n: lin(Z[n][0])), val(lambda n: lin(Z[n][1])), val(lambda n: kits.SHARE[n]), val(lambda n: Z[n][2]), val(lambda n: Z[n][3]), val(lambda n: Z[n][4])], 1)); V.append(v); F.append(f + k); k += len(v)
        if p["low"]: a, b = p["low"]; LV.append(a); LF.append(b + lk); lk += len(a)
    o = mesh("hi_" + bone, np.concatenate(V), np.concatenate(F)); c = np.concatenate(C)
    for i, nm in enumerate(("cd", "cl", "sh")): o.data.attributes.new(nm, "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([c[:, 3 * i:3 * i + 3], np.ones((len(c), 1))], 1).astype(np.float32).ravel())
    for i, nm in enumerate(("metal", "st", "rough")): o.data.attributes.new(nm, "FLOAT", "POINT").data.foreach_set("value", c[:, 9 + i].astype(np.float32))
    o.data.shade_smooth(); hi[bone] = o; low[bone] = mesh("low_" + bone, np.concatenate(LV), np.concatenate(LF)); g = low[bone].vertex_groups.new(name=bone); g.add(range(len(low[bone].data.vertices)), 1., "REPLACE")
L_ = list(low.values()); q = np.concatenate([np.array([v.co for v in o.data.vertices]) for o in L_]); log("dense", sum(len(o.data.polygons) for o in hi.values()), "game", sum(len(o.data.polygons) for o in L_), "box", q.min(0).round(2).tolist(), q.max(0).round(2).tolist(), {k: len(o.data.polygons) for k, o in low.items()})
bpy.ops.object.select_all(action="DESELECT")
for o in list(hi.values()) + L_: o.select_set(True)
bpy.context.view_layer.objects.active = L_[0]; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38)); bpy.ops.object.select_all(action="DESELECT"); os.makedirs(f"{D}/walkers", exist_ok=True); os.makedirs(f"{D}/out", exist_ok=True)


def mat(kind):
    m = bpy.data.materials.new(kind); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); out = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission"); L.new(em.outputs[0], out.inputs[0])
    def At(nm): a = N.new("ShaderNodeAttribute"); a.attribute_name = nm; return a
    if kind == "share": L.new(At("sh").outputs["Color"], em.inputs[0]); return m
    if kind == "mr": c = N.new("ShaderNodeCombineColor"); L.new(At("metal").outputs["Fac"], c.inputs[0]); L.new(At("rough").outputs["Fac"], c.inputs[1]); L.new(c.outputs[0], em.inputs[0]); return m
    g = N.new("ShaderNodeNewGeometry"); s = N.new("ShaderNodeMath"); s.operation = "SUBTRACT"; L.new(g.outputs["Pointiness"], s.inputs[0]); L.new(At("st").outputs["Fac"], s.inputs[1])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -.07; mr.inputs["From Max"].default_value = .07; L.new(s.outputs[0], mr.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(mr.outputs[0], mx.inputs[0]); L.new(At("cd").outputs["Color"], mx.inputs[6]); L.new(At("cl").outputs["Color"], mx.inputs[7])
    v = N.new("ShaderNodeMix"); v.data_type = "RGBA"; v.blend_type = "MULTIPLY"; v.inputs[0].default_value = .3; nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 5; nz.inputs["Detail"].default_value = 5; r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .3; r.inputs["From Max"].default_value = .7; r.inputs["To Min"].default_value = .55
    L.new(g.outputs["Position"], nz.inputs["Vector"]); L.new(nz.outputs[0], r.inputs["Value"]); L.new(mx.outputs[2], v.inputs[6]); L.new(r.outputs[0], v.inputs[7]); L.new(v.outputs[2], em.inputs[0]); return m


def skeleton():
    arm = bpy.data.objects.new("rig", bpy.data.armatures.new("rig")); sc.collection.objects.link(arm); bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
    for n, (par, head, tail) in sj_body.skeleton(J, MARKS, ARMS == "fists").items():
        e = arm.data.edit_bones.new(n); e.head, e.tail = Vector(head), Vector(tail)
        if par: e.parent = arm.data.edit_bones[par]
    bpy.ops.object.mode_set(mode="OBJECT"); bpy.ops.object.select_all(action="DESELECT")
    for c in L_: c.select_set(True); c.hide_render = False
    bpy.context.view_layer.objects.active = L_[0]; bpy.ops.object.join(); body = bpy.context.object; body.name = NAME; body.parent = arm; body.modifiers.new("a", "ARMATURE").object = arm; arm["J"] = {k: list(v) for k, v in J.items()}; return body


if "--shape" in ARG:                                   # a grey look at the dense pieces in their paints, nothing baked
    for o in L_: bpy.data.objects.remove(o)
    MT = {}
    for bone, o in hi.items():
        m = bpy.data.materials.new(bone); m.use_nodes = True; nt = m.node_tree; b = [x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"][0]; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[0].default_value = .5
        for k, nm in ((6, "cd"), (7, "cl")): a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = nm; nt.links.new(a.outputs["Color"], mx.inputs[k])
        nt.links.new(mx.outputs[2], b.inputs["Base Color"]); a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "rough"; nt.links.new(a.outputs["Fac"], b.inputs["Roughness"]); o.data.materials.append(m)
    bpy.ops.wm.save_as_mainfile(filepath=f"{D}/walkers/{NAME}_shape.blend", compress=True); log("shape saved"); sys.exit(0)
MAT = {k: mat(k) for k in ("base", "mr", "share")}
for o in hi.values(): o.data.materials.append(MAT["base"])
for c in L_: c.select_set(True)
bpy.context.view_layer.objects.active = L_[0]; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0012, margin_method="ADD"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0012, shape_method="AABB"); bpy.ops.object.mode_set(mode="OBJECT")
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("THREADS", "5")); MM = bpy.data.materials.new(NAME); MM.use_nodes = True; nt = MM.node_tree
SZ = {"base": TEX, "normal": TEX, "mr": TEX // 2, "ao": TEX // 2, "share": TEX // 2}; img = {k: bpy.data.images.new(k, SZ[k], SZ[k], alpha=False) for k in SZ}
for k in ("normal", "ao", "mr", "share"): img[k].colorspace_settings.name = "Non-Color"
node = nt.nodes.new("ShaderNodeTexImage"); nt.nodes.active = node; b = sc.render.bake; b.use_selected_to_active = True; b.margin = max(3, TEX // 300); b.use_clear = False; w = bpy.data.worlds.new("w"); sc.world = w
for c in L_: c.data.materials.append(MM)
for k, typ, smp in (("base", "EMIT", 4), ("mr", "EMIT", 1), ("share", "EMIT", 1), ("normal", "NORMAL", 4), ("ao", "AO", 24)):
    node.image = img[k]; sc.cycles.samples = smp
    for o in hi.values(): o.data.materials[0] = MAT.get(k, MAT["base"])
    for n, c in low.items():
        for x in L_: x.hide_render = x is not c
        for m, h in hi.items(): h.hide_render = m != n and (k != "ao" or m[:7] in ("dn_farm", "dn_foot"))
        bpy.ops.object.select_all(action="DESELECT"); hi[n].select_set(True); c.select_set(True); bpy.context.view_layer.objects.active = c; b.cage_extrusion = .035; b.max_ray_distance = .09; bpy.ops.object.bake(type=typ)
def px(i): a = np.array(i.pixels[:], dtype=np.float32).reshape(i.size[1], i.size[0], 4); k = TEX // i.size[0]; return a if k == 1 else a.repeat(k, 0).repeat(k, 1)
ao = px(img["ao"])[..., 0]; base = px(img["base"]); base[..., :3] *= (.4 + .6 * ao)[..., None]; img["base"].pixels = base.ravel(); mr = px(img["mr"])
orm = np.ones((TEX, TEX, 4), np.float32); orm[..., 0] = ao; orm[..., 1] = np.clip(mr[..., 1], .1, 1); orm[..., 2] = mr[..., 0]; io = bpy.data.images.new("orm", TEX, TEX, alpha=False); io.colorspace_settings.name = "Non-Color"; io.pixels = orm.ravel()
cov = base[..., :3].max(2) > .0005; log("colour 5/50/95", np.percentile(base[..., :3].mean(2)[cov] * 255, (5, 50, 95)).round().tolist(), "uv used", round(float(cov.mean()), 2))
np.save(f"{D}/out/{NAME}.share.npy", (np.clip(px(img["share"])[::-1, :, :3], 0, 1) * 255 + .5).astype(np.uint8))
N, L = nt.nodes, nt.links; bs = [x for x in N if x.type == "BSDF_PRINCIPLED"][0]
def tex(i): t = N.new("ShaderNodeTexImage"); t.image = i; i.pack(); return t
L.new(tex(img["base"]).outputs[0], bs.inputs["Base Color"]); nm = N.new("ShaderNodeNormalMap"); L.new(tex(img["normal"]).outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], bs.inputs["Normal"]); s = N.new("ShaderNodeSeparateColor"); L.new(tex(io).outputs[0], s.inputs[0]); L.new(s.outputs[1], bs.inputs["Roughness"]); L.new(s.outputs[2], bs.inputs["Metallic"])
g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree"); g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat"); gn = N.new("ShaderNodeGroup"); gn.node_tree = g; L.new(s.outputs[0], gn.inputs[0]); N.remove(node)
for h in list(hi.values()): m_ = h.data; bpy.data.objects.remove(h); bpy.data.meshes.remove(m_)
body = skeleton(); bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=f"{D}/walkers/{NAME}.blend", compress=True); log("done", len(body.data.polygons), "tris")
