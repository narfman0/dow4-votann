"""Characters and berserkers: beserk (two-handed axe), beserk_gauntlet (two power fists), high_kahl, grimnyr, iron_master.

The maker's joints are ball and socket: their centres were measured with pegs.py, so a part is seated by putting socket on ball (seat()).
"""
import numpy as np
from kits import PALETTE, SHARE, LAY, turn, Zo, unit, ss, near, both, MIR, chain, on_floor, left_hand

KITS, OTHER = {}, {}
MOVE = {n: {"moveSpeed": v} for n, v in dict(beserk=5.5, beserk_gauntlet=6.1, high_kahl=6.5, grimnyr=2.7, iron_master=7.1).items()}          # footspeed.py, mean of both feet


def laid(p, turns=LAY):
    p = np.asarray(p, float)
    for ax, deg in turns: p = p @ turn(ax, deg).T
    return p


def seat(file, role, socket, ball, turns=LAY, **more):
    """a part whose socket (as printed) goes onto a ball (seated)"""
    return dict(file=file, role=role, turns=turns, off=tuple(np.subtract(ball, laid(socket, turns))), **more)


# ---------- Cthonian Beserks: legs, body with head and arms to the wrist, hands with what they hold
BE = "bes/"
HIP = laid((24.99, 21.13, 15.46)) + (-24.99, 15.46, -4.2)              # ball on the legs, soles at z 0
_b2 = seat(BE + "Body_-_Pose_2.stl", "chest", (1.32, -11.05, 9.47), HIP)
_w2 = {k: laid(p) + _b2["off"] for k, p in dict(R=(-8.83, -5.29, 10.19), L=(5.76, -5.63, 16.27)).items()}
AXE_TURN = [("Y", -40.2), ("X", 90)]
BESERK = {
    "body": dict(file=BE + "Legs_-_D.stl", role="body", off=(-24.99, 15.46, -4.2)),
    "torso": _b2,
    "axe": seat(BE + "Axe_-_Pose_2.stl", "handR", (-2.75, -.28, 6.165), _w2["R"], AXE_TURN, cut=lambda p, r: ~ax_fist(p, r, "L") & ~ax_fist(p, r, "R"), nocut=True, tris=1.4),
    "fistR": seat(BE + "Axe_-_Pose_2.stl", "fistR", (-2.75, -.28, 6.165), _w2["R"], AXE_TURN, cut=lambda p, r: ax_fist(p, r, "R"), nocut=True, tris=.9),
    "fistL": seat(BE + "Axe_-_Pose_2.stl", "handL", (-2.75, -.28, 6.165), _w2["R"], AXE_TURN, cut=lambda p, r: ax_fist(p, r, "L"), nocut=True, tris=.9),
}


# ---------- helpers
LOOSE = dict(line=((0, 0, 0), (0, 0, 1)), grip=(0, 0, 0), keep=lambda p: p[:, 0] > 9999)     # what a hand holds is said by the part's own weights
def kits_place(p, part): return laid(p, part["turns"]) + part["off"]


def poly(a, b, pts):
    """points inside an outline drawn in two coordinates (read off a grid picture)"""
    q = np.asarray(pts, float); ins = np.zeros(len(a), bool)
    for (x0, y0), (x1, y1) in zip(q, np.roll(q, -1, 0)):
        if y0 != y1: ins ^= ((y0 > b) != (y1 > b)) & (a < (x1 - x0) * (b - y0) / (y1 - y0) + x0)
    return ins


def shell(p, r, at, tol, twins=True):
    """pieces of a part whose middle lies near a place (and near its mirror image)"""
    n = int(r.max()) + 1; o = np.argsort(r, kind="stable"); k = np.searchsorted(r[o], np.arange(n)); m = (np.minimum.reduceat(p[o], k) + np.maximum.reduceat(p[o], k)) / 2; at = np.array(at, float); q = np.linalg.norm(m - at, axis=1) < tol
    return (q | (np.linalg.norm(m - at * (-1, 1, 1), axis=1) < tol) if twins else q)[r]


def rod(p, a, b):
    """distance to a line piece and the share of the way along it"""
    a, b = np.array(a, float), np.array(b, float); t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(p - a - t[:, None] * (b - a), axis=1), t


def settle(ctx, clips, skip, since=.45, most=50, pull=1.):
    """The dead come to rest: the last pose is tipped over the ground until the body lies as low as it can on its own pack and pads (borrowed deaths know neither), eased in from the share `since` of the clip."""
    import bpy, math
    from mathutils import Matrix, Vector
    arm, sc, body = ctx["arm"], ctx["sc"], ctx["body"]; root = [b for b in arm.pose.bones if b.parent is None and b.name == "bip01"][0]; aw = arm.matrix_world; told = {}
    gi = {g.index for g in body.vertex_groups if g.name.strip() in skip}; use = np.array([max(v.groups, key=lambda g: g.weight).group not in gi for v in body.data.vertices])
    def verts(): e = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); q = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", q); q = q.reshape(-1, 3) @ np.array(e.matrix_world.to_3x3()).T + np.array(e.matrix_world.translation); e.to_mesh_clear(); return q
    for n in clips:
        a = ctx["acts"][n]; ctx["use"](a); f0, f1 = [int(round(x)) for x in a.frame_range]; sc.frame_set(f1); V = verts()[use]; mid = V.mean(0); X = V - mid
        def turn_(p, r): return np.array(Matrix.Rotation(math.radians(p), 3, "X") @ Matrix.Rotation(math.radians(r), 3, "Y"))
        def high(p, r): z = X @ turn_(p, r).T[:, 2]; return -np.percentile(z, .5) + pull * .002 * (abs(p) + abs(r)) / 10
        best = min(((high(p, r), p, r) for p in range(-most, most + 1, 5) for r in range(-most, most + 1, 5))); best = min((high(p, r), p, r) for p in range(best[1] - 4, best[1] + 5, 2) for r in range(best[2] - 4, best[2] + 5, 2)); told[n] = (round(high(0, 0), 2), "->", round(best[0], 2), best[1:])
        M = []
        for f in range(f0, f1 + 1): sc.frame_set(f); M.append(root.matrix.copy())
        for i, m in enumerate(M):
            t = i / (f1 - f0); w = float(ss(t, since, min(since + .35, 1))); sc.frame_set(f0 + i); c = Vector(V.mean(0)); R = Matrix(turn_(best[1] * w, best[2] * w).tolist()).to_4x4(); P = Matrix.Translation(c) @ R @ Matrix.Translation(-c); root.rotation_mode = "QUATERNION"; root.matrix = aw.inverted() @ P @ aw @ m; bpy.context.view_layer.update(); root.keyframe_insert("location", frame=f0 + i); root.keyframe_insert("rotation_quaternion", frame=f0 + i)
    ctx["log"]("the dead come to rest, middle above the ground:", told)


def level(ctx, clip, s, aim, keep=.3, part=.6, up=0.):
    """A firing clip made for a pistol points a heavy gun at the sky: turn forearm (part) and hand down until the barrel (rest direction aim) is level; keep: share of the kick that stays."""
    import bpy, math
    from mathutils import Matrix, Vector
    arm, sc, B = ctx["arm"], ctx["sc"], ctx["B"]; a = ctx["acts"][clip]; ctx["use"](a); f0, f1 = [int(round(x)) for x in a.frame_range]; aw = arm.matrix_world; ai = aw.inverted(); H, F = arm.pose.bones[B["hand" + s]], arm.pose.bones[B["farm" + s]]; r = (aw @ H.bone.matrix_local).to_quaternion(); G = []
    for f in range(f0, f1 + 1): sc.frame_set(f); h, e = aw @ H.matrix, aw @ F.matrix; d = h.to_quaternion() @ r.inverted() @ Vector(aim).normalized(); G.append((h.copy(), e.copy(), d, math.asin(max(-1, min(1, d.z)))))
    e0 = min(g[3] for g in G)
    for f, (h, e, d, el) in zip(range(f0, f1 + 1), G):
        ax = Vector((d.x, d.y, 0)).normalized().cross(Vector((0, 0, 1))); t = up + keep * (el - e0) - el; R1, R2 = Matrix.Rotation(t * part, 4, ax), Matrix.Rotation(t * (1 - part), 4, ax); c = e.translation; e2 = Matrix.Translation(c) @ R1 @ Matrix.Translation(-c) @ e; h1 = Matrix.Translation(c) @ R1 @ Matrix.Translation(-c) @ h; c = h1.translation.copy(); h2 = Matrix.Translation(c) @ R2 @ Matrix.Translation(-c) @ h1
        sc.frame_set(f)
        for b, m in ((F, e2), (H, h2)): b.rotation_mode = "QUATERNION"; b.matrix = ai @ m; bpy.context.view_layer.update(); b.keyframe_insert("rotation_quaternion", frame=f); b.keyframe_insert("location", frame=f)


SPINE1 = {"spine": "bip01 spine", "spine1": "bip01 spine1", "chest": "bip01 spine1", "neck": "bip01 neck", "head": "bip01 head"}


def borrow(ctx, rig, clip, name, bones=(), more={}, slow=1.):
    """A clip of another rig, bone by bone: how far each bone is turned in the world against its rest pose. bones: this file's names -> the other rig's; more: the same for real bone names (cloak)."""
    import bpy, os
    from mathutils import Matrix, Vector
    arm, sc = ctx["arm"], ctx["sc"]; D = os.environ.get("KITS", os.path.expanduser("~/.cache/votann")); before = set(bpy.data.objects); acts = set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=f"{D}/rigs/{rig}.glb"); new = [o for o in bpy.data.objects if o not in before]; src = [o for o in new if o.type == "ARMATURE"][0]
    for tr in src.animation_data.nla_tracks: tr.mute = True
    act = [a for a in bpy.data.actions if a not in acts and a.name.split(".")[0] == clip][0]; src.animation_data.action = act
    if len(act.slots): src.animation_data.action_slot = [s for s in act.slots if s.target_id_type in ("OBJECT", "UNSPECIFIED")][0]
    real = {b.name.strip(): b.name for b in src.data.bones}; B = ctx["B"]; pairs = {"bip01": "bip01"}
    for k, b in B.items():
        t = dict(bones).get(k, b.strip())
        if t in real and b in arm.data.bones: pairs[b] = t
    pairs.update(more); pairs = {[x.name for x in arm.data.bones if x.name.strip() == a.strip()][0]: real[b] for a, b in pairs.items()}; order = [b.name for b in arm.data.bones if b.name in pairs]
    sw, aw = src.matrix_world, arm.matrix_world; r0 = {t: (sw @ src.data.bones[t].matrix_local) for t in pairs.values()}; m0 = {b: (aw @ arm.data.bones[b].matrix_local) for b in order}; hip = B["pelvis"]; k = m0[hip].translation.z / r0[pairs[hip]].translation.z
    al = {b: Matrix().to_quaternion() for b in order}                    # limbs that rest in another direction are laid along the other rig's first
    for s in "LR":
        for x, y in (("uarm", "farm"), ("farm", "hand"), ("thigh", "calf"), ("calf", "foot")):
            p, q = B[x + s], B[y + s]; al[p] = (m0[q].translation - m0[p].translation).rotation_difference(r0[pairs[q]].translation - r0[pairs[p]].translation)
        al[B["hand" + s]] = al[B["farm" + s]]
    f0, f1 = [int(round(x)) for x in act.frame_range]; F = []
    for f in range(f0, f1 + 1): sc.frame_set(f); F.append({b: sw @ src.pose.bones[pairs[b]].matrix for b in order})
    for o in new: bpy.data.objects.remove(o)
    for a in list(bpy.data.actions):
        if a not in acts: bpy.data.actions.remove(a)
    a = bpy.data.actions.new(name); arm.animation_data_create(); arm.animation_data.action = a; ctx["acts"][name] = a
    for b in arm.pose.bones: b.matrix_basis = Matrix()
    for i, P in enumerate(F):
        for b in order:
            pb = arm.pose.bones[b]; q = P[b].to_quaternion() @ r0[pairs[b]].to_quaternion().inverted() @ al[b] @ m0[b].to_quaternion(); m = q.to_matrix().to_4x4()
            if b in ("bip01", hip): m.translation = m0[b].translation + (P[b].translation - r0[pairs[b]].translation) * k
            else: bpy.context.view_layer.update(); par = pb.parent; m.translation = aw @ (par.matrix @ par.bone.matrix_local.inverted() @ pb.bone.matrix_local).translation
            pb.rotation_mode = "QUATERNION"; pb.matrix = aw.inverted() @ m; bpy.context.view_layer.update(); pb.keyframe_insert("rotation_quaternion", frame=i * slow); pb.keyframe_insert("location", frame=i * slow)
    ctx["log"]("borrowed", rig, clip, "as", name, len(order), "bones", len(F), "frames")


def lie(ctx, skip, eps=.012, die=.5):
    """like on_floor, but only the body counts: weapons and cloak (vertex groups named in skip) may dip into the ground, so that the dead do not lie on top of their gun.
    die: share of the lowest points (percent) that may sink in death"""
    import bpy
    arm, sc, body = ctx["arm"], ctx["sc"], ctx["body"]; root = [b for b in arm.pose.bones if b.parent is None and b.name == "bip01"][0]; up = np.linalg.solve(np.array(arm.matrix_world.to_3x3()), np.array((0, 0, 1.))); told = {}
    gi = {g.index for g in body.vertex_groups if g.name.strip() in skip}; use = np.array([max(v.groups, key=lambda g: g.weight).group not in gi for v in body.data.vertices])
    for n in ctx["want"]:
        if n not in ctx["acts"]: continue
        a = ctx["acts"][n]; ctx["use"](a); f0, f1 = [int(round(x)) for x in a.frame_range]; low = []; dead = n.startswith("die"); pad = 1 if dead else 3; mode = "edge" if dead else "wrap"
        for f in range(f0, f1 + 1):
            sc.frame_set(f); e = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); q = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", q); q = q.reshape(-1, 3) @ np.array(e.matrix_world.to_3x3()).T[:, 2] + e.matrix_world.translation.z; low.append(np.percentile(q[use], die if dead else .15)); e.to_mesh_clear()
        need = np.maximum(-np.array(low) - eps, 0); told[n] = round(float(need.max()), 2)
        if need.max() < .01: continue
        w = np.pad(need, pad, mode=mode); w = np.max([w[k:len(w) - 2 * pad + k] for k in range(2 * pad + 1)], axis=0); w = np.convolve(np.pad(w, pad, mode=mode), np.ones(2 * pad + 1) / (2 * pad + 1), "valid")
        if not dead: w[-1] = w[0]
        M = []
        for f in range(f0, f1 + 1): sc.frame_set(f); M.append(root.matrix.copy())
        for f, m, h in zip(range(f0, f1 + 1), M, w): sc.frame_set(f); m = m.copy(); m.translation = [m.translation[i] + up[i] * h for i in range(3)]; root.matrix = m; bpy.context.view_layer.update(); root.keyframe_insert("location", frame=f)
    ctx["log"]("body lifted onto the floor by up to", told)


# ---------- hands on a long weapon, for clips made for another weapon
def best_path(cost, move):
    """cheapest way through states over time: cost[frame, state], move[state, state]"""
    c = cost[0].copy(); back = []
    for k in cost[1:]: t = c[:, None] + move; b = t.argmin(0); back.append(b); c = t[b, np.arange(len(b))] + k
    s = [int(c.argmin())]
    for b in back[::-1]: s.append(int(b[s[-1]]))
    return np.array(s[::-1])


def smooth(v, n, loop): return np.convolve(np.pad(v, n, mode="wrap" if loop else "edge"), np.ones(2 * n + 1) / (2 * n + 1), "valid")


def two_hands(ctx, weapon, J, line, tip, mid, head, runs, hold=(), let=(), gap=4.6, reach=.985, own=None):
    """Both fists on a long weapon in clips made for another one. The weapon turns with the rig's weapon bone; each fist (own part, segment fistR and handL) slides along the haft
    and turns about it, so that the right wrist meets the arm where the clip has it and the left one can be reached; out of reach the left hand lets go softly.
    line: a point of the haft (kit), tip: its direction; mid: kit place that lies on the rig's own weapon head `head` (rest, metres); runs: how far (R, L) may slide, kit units along tip;
    hold: clips that keep the sculpted arms in front of the chest; let: clips in which the left hand lets go after some frames."""
    import bpy, math
    from mathutils import Matrix, Vector
    arm, sc, A, B = ctx["arm"], ctx["sc"], ctx["A"], ctx["B"]; aw = np.array(arm.matrix_world); ai = np.linalg.inv(aw); pb = arm.pose.bones
    B = dict(B, wpn=weapon); rest = {k: aw @ np.array(arm.data.bones[b].matrix_local) for k, b in B.items() if b in arm.data.bones}; tell = {}
    def M4(k): m = np.eye(4); m[:3, :3], m[:3, 3] = A[k]; return m
    K = {k: M4(k) for k in A}; at = lambda m, p: m[:3, :3] @ np.asarray(p, float) + m[:3, 3]; orth = lambda m: np.array(Matrix(m[:3, :3].tolist()).to_quaternion().to_matrix()); SC = ctx["SC"]
    def turned(a, b): return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())
    def roll(p, u, t): m = np.eye(4); m[:3, :3] = np.array(Matrix.Rotation(t, 3, Vector(u))); m[:3, 3] = p - m[:3, :3] @ p; return m
    KW = K["handR"]; tip = unit(tip); line = np.array(line, float); order = ("uarmR", "farmR", "handR", "wpn", "uarmL", "farmL", "handL"); W = {s: np.array(J["hand" + s], float) for s in "RL"}
    PH = np.radians(np.arange(0, 360, 10)); dp = np.abs(PH[:, None] - PH[None]); dp = np.minimum(dp, 2 * np.pi - dp); fk = {s: unit(np.subtract(J["hand" + s], J["farm" + s])) for s in "RL"}
    def grip(D, s, dist, phi):                                          # kit -> world of a fist slid along and turned about the haft
        u = D[:3, :3] @ unit(KW[:3, :3] @ tip); m = roll(at(D @ KW, line), u, phi) @ D @ KW; m[:3, 3] += u * dist * SC; return m
    off = np.asarray(head, float) - at(KW, mid)                          # our weapon head onto the rig's
    for n in ctx["want"]:
        if n not in ctx["acts"]: continue
        a = ctx["acts"][n]; ctx["use"](a); f0, f1 = [int(round(x)) for x in a.frame_range]; F = range(f0, f1 + 1); P = []; res = []; loop = n.startswith(("idle", "daemonhammer_run", "run", "move"))
        for f in F: sc.frame_set(f); P.append({k: aw @ np.array(pb[b].matrix) for k, b in B.items() if k in order + ("chest",)})
        if n in hold:
            for q in P:
                o = {}; C = q["chest"] @ np.linalg.inv(rest["chest"]) @ K["chest"]
                for k, s in zip(order, ("uarmR", "farmR", "handR", "handR", "uarmL", "farmL", "handL")): m = C @ np.linalg.inv(K[s]) @ rest[k]; m[:3, :3] = orth(m); o[k] = m
                res.append(o)
        else:
            DW = []; SR = []; CR = np.zeros((len(P), len(PH)))
            for i, q in enumerate(P):
                D = q["wpn"] @ np.linalg.inv(rest["wpn"]); t = np.eye(4); t[:3, 3] = off; D = D @ t; DW.append(D); u = D[:3, :3] @ unit(KW[:3, :3] @ tip); hr = q["handR"][:3, 3]; SR.append((hr - at(D @ KW, W["R"])) @ u / SC); fore = unit(hr - q["farmR"][:3, 3])
                for j, ph in enumerate(PH): CR[i, j] = (np.degrees(np.arccos(np.clip(unit(grip(D, "R", 0, ph)[:3, :3] @ fk["R"]) @ fore, -1, 1))) / 40) ** 2
            SR = smooth(np.clip(SR, *sorted((runs[0], 0))), 2, loop); ph = np.unwrap(PH[best_path(CR, (dp * 3) ** 2)]); ph = smooth(ph, 2, False); wr = []; GR = []
            for i, q in enumerate(P):
                g = grip(DW[i], "R", SR[i], ph[i]); d = q["handR"][:3, 3] - at(g, W["R"]); DW[i][:3, 3] += d; g[:3, 3] += d; GR.append(g); wr.append(np.degrees(np.arccos(np.clip(unit(g[:3, :3] @ fk["R"]) @ unit(q["handR"][:3, 3] - q["farmR"][:3, 3]), -1, 1))))
            gs = np.linspace(0, runs[1], 10); st = [(x, y) for x in range(len(gs)) for y in range(len(PH))]; ix = np.array(st); CL = np.zeros((len(P), len(st))); far = np.zeros_like(CL); ll = (np.array(W["L"]) - W["R"]) @ tip      # < 0: towards the pommel
            for i, q in enumerate(P):
                sh, el, ha = (q[k][:3, 3] for k in ("uarmL", "farmL", "handL")); L1, L2 = np.linalg.norm(el - sh), np.linalg.norm(ha - el); L = (L1 + L2) * reach; G0 = [grip(DW[i], "L", 0, p_) for p_ in PH]; w0 = np.array([at(m, W["L"]) for m in G0]); fd = np.array([unit(m[:3, :3] @ fk["L"]) for m in G0]); u = DW[i][:3, :3] @ unit(KW[:3, :3] @ tip)
                w = w0[ix[:, 1]] + gs[ix[:, 0], None] * u * SC; v = w - sh; d = np.linalg.norm(v, axis=1); dc = np.minimum(d, L); x = (L1 ** 2 - L2 ** 2 + dc ** 2) / (2 * dc); hh = np.sqrt(np.maximum(L1 ** 2 - x ** 2, 0)); dn = v / d[:, None]; pole = el - sh + np.array((.12, .05, -.3)); pole = pole - dn * (dn @ pole)[:, None]; pole /= np.linalg.norm(pole, axis=1)[:, None]
                e2 = sh + dn * x[:, None] + pole * hh[:, None]; fa = w - e2; fa /= np.linalg.norm(fa, axis=1)[:, None]; an = np.degrees(np.arccos(np.clip((fa * fd[ix[:, 1]]).sum(1), -1, 1))); far[i] = np.maximum(d - L, 0); close = np.maximum(gap - (SR[i] - ll - gs[ix[:, 0]]), 0); CL[i] = (an / 40) ** 2 + (far[i] / .04) ** 2 * 3 + close ** 2 * 4 + (gs[ix[:, 0]] / 12) ** 2
            mv = (dp[ix[:, 1]][:, ix[:, 1]] * 3) ** 2 + ((gs[ix[:, 0]][:, None] - gs[ix[:, 0]][None]) * .7) ** 2; pt = best_path(CL, mv); sL = smooth(gs[ix[pt, 0]], 2, loop); pL = smooth(np.unwrap(PH[ix[pt, 1]]), 2, False); T = far[np.arange(len(P)), pt]
            on = 1 - ss(T, .04, .14); k3 = [np.roll(np.pad(on, 4, mode="edge"), k)[4:-4] for k in range(-3, 4)]; on = smooth(np.min(k3, axis=0), 3, False); 
            if n in let: on = on * (1 - ss(np.arange(len(P)), 2, 9))
            for i, q in enumerate(P):
                o = {"wpn": DW[i] @ rest["wpn"]}; m = GR[i] @ np.linalg.inv(KW) @ rest["handR"]; m[:3, :3] = orth(m); o["handR"] = m; g = grip(DW[i], "L", sL[i], pL[i]); goal = g @ np.linalg.inv(K["handL"]) @ rest["handL"]; t = at(g, W["L"]); w = on[i]
                sh, el, ha = (q[k][:3, 3] for k in ("uarmL", "farmL", "handL")); L1, L2 = np.linalg.norm(el - sh), np.linalg.norm(ha - el); t = ha + (t - ha) * w; d = t - sh; r = min(np.linalg.norm(d), (L1 + L2) * .996); d = unit(d); t = sh + d * r; x = (L1 ** 2 - L2 ** 2 + r * r) / (2 * r); hh = math.sqrt(max(L1 ** 2 - x * x, 0))
                pole = el - sh + np.array((.12, .05, -.3)) * w; pole = unit(pole - d * (pole @ d)); e2 = sh + d * x + pole * hh
                m = q["uarmL"].copy(); m[:3, :3] = turned(el - sh, e2 - sh) @ m[:3, :3]; o["uarmL"] = m; m = q["farmL"].copy(); m[:3, :3] = turned(ha - el, t - e2) @ m[:3, :3]; m[:3, 3] = e2; o["farmL"] = m
                qa, qb = (Matrix(orth(x_).tolist()).to_quaternion() for x_ in (q["handL"], goal)); m = np.eye(4); m[:3, :3] = np.array(qa.slerp(qb, float(w)).to_matrix()); m[:3, 3] = t; o["handL"] = m; res.append(o)
            tell[n] = f"right wrist {min(wr):.0f}-{max(wr):.0f} deg at {SR.min():.1f}..{SR.max():.1f}, left at {sL.min():.1f}..{sL.max():.1f}, held {(on > .9).mean():.0%}"
        for f, o in zip(F, res):
            sc.frame_set(f)
            for k in order:
                if k not in o: continue
                b = pb[B[k]]; b.rotation_mode = "QUATERNION"; b.matrix = Matrix((ai @ o[k]).tolist()); bpy.context.view_layer.update(); b.keyframe_insert("rotation_quaternion", frame=f); b.keyframe_insert("location", frame=f)
    for k, v in tell.items(): ctx["log"]("two hands", k, v)


# ---------- the berserker's trousers and body
BEJ = MIR(dict(thighL=(3.5, .2, 13.4), calfL=(4.8, -.4, 8.6), footL=(5.2, .9, 3.3), heelL=(4.5, 3.4, 0), toeL=(6.5, -4.2, 0)))
BEJ.update(pelvis=(0, .2, 13.4), spine=(0, .3, 17.5), spine1=(0, .5, 20), chest=(0, .8, 22.5), neck=(0, .4, 28.2), head=(0, -.2, 29.6),
           uarmL=(5.6, .5, 26), farmL=(7.4, 0, 22.4), handL=tuple(_w2["L"]), tipL=(3, -9.5, 22), uarmR=(-6, 1.2, 26), farmR=(-8.7, 3.2, 22.6), handR=tuple(_w2["R"]), tipR=(-11, -3.6, 22.8))


def surface(p, e, start, far, ok=None):
    """way along the surface from the places in start (kit units), up to far, only over places in ok"""
    if ok is not None: e = e[ok[e[:, 0]] & ok[e[:, 1]]]
    d = np.full(len(p), 1e9); l = np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1); d[start] = 0
    while True:
        k = d.copy(); np.minimum.at(d, e[:, 0], k[e[:, 1]] + l); np.minimum.at(d, e[:, 1], k[e[:, 0]] + l)
        if (np.minimum(d, far) == np.minimum(k, far)).all(): return d


def plug(file, rings, n=28):
    """a closed body of elliptic rings (centre, half axis a, half axis b), to look at through holes where touching parts were cut apart; written once by running this file"""
    T = []; R = [np.array([np.array(c, float) + np.array(a) * np.cos(t) + np.array(b) * np.sin(t) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]) for c, a, b in rings]
    for p, q in zip(R, R[1:]):
        for i in range(n): j = (i + 1) % n; T += [(p[i], p[j], q[j]), (p[i], q[j], q[i])]
    for r, c, s in ((R[0], rings[0][0], -1), (R[-1], rings[-1][0], 1)):
        for i in range(n): j = (i + 1) % n; T.append((c, r[i], r[j])[::s] if s > 0 else (c, r[j], r[i]))
    T = np.array(T, np.float32); m = T.mean((0, 1)); nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    if (nn * (T.mean(1) - m)).sum() < 0: T = T[:, ::-1]
    d = np.zeros(len(T), np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])); d["v"] = T
    with open(file, "wb") as f: f.write(b" " * 80 + np.uint32(len(T)).tobytes()); d.tofile(f)


def limb(pts, r):
    """rings round a chain of points"""
    pts = [np.array(p, float) for p in pts]; out = []
    for a, b in zip(pts, pts[1:]):
        u = unit(b - a); v = unit(np.cross(u, (.3, .8, .5))); w = np.cross(u, v)
        for t in np.linspace(0, 1, 7): out.append((a + (b - a) * t, v * r, w * r))
    return out


def bare(name, J, headzone, reach, trunk, blend=2.2):
    """a bare trunk: head and beard; arms = what lies within reach (L, R) of the wrist along the skin, so that they part from the chest in the armpit; trunk: what never belongs to an arm where it only touches one; belt with the hips"""
    def f(W, p, r, I, side, put):
        x, y, z = p.T; W[:] = 0; hd = headzone(p); t = ss(z, 18, 22.5); W[:, I("chest")] = t; W[:, I("pelvis")] = 1 - t; e = KITS[name]["edges"]
        for s, g, far in (("L", 1, reach[0]), ("R", -1, reach[1])):
            a0, a1, a2 = (np.array(J[k + s]) for k in ("uarm", "farm", "hand")); ok = ((rod(p, a0, a1)[0] < 4.4) | (rod(p, a1, a2)[0] < 3.6)) & ~trunk(p) & (hd < .5); d = surface(p, e, near(p, a2) < 1.3, far + blend + 1, ok); m = ss(d, far + blend, far - blend) * (1 - hd)
            q = (d < far - blend)[e]; tr = trunk(p); q = (q[:, 0] & tr[e[:, 1]]) | (q[:, 1] & tr[e[:, 0]]); KITS[name].setdefault("touch", {})[s] = p[e[q]].mean(1)          # where the arm only touches the trunk
            c = chain(p, [a0, a1, a2 + 9 * unit(a2 - a1)], 2.4)[:, :2]; W *= (1 - m)[:, None]; W[:, I(side("uarm" + s))] += m * c[:, 0]; W[:, I(side("farm" + s))] += m * (1 - c[:, 0])
        W *= (1 - hd)[:, None]; W[:, I("head")] += hd
    return f


def apart(name, r):
    """low mesh: no faces where arm and trunk touch"""
    def f(p):
        t = np.concatenate(list(KITS[name]["touch"].values())); t = t[::max(1, len(t) // 1500)]; return np.min([near(p, q) for q in t], axis=0) > r if len(t) else np.ones(len(p), bool)
    return f


def b2_beard(p): return poly(p[:, 0], p[:, 2], [(-2.75, 29.7), (-3, 28), (-4.1, 25.5), (-4.2, 23), (-3.3, 21.8), (-2.9, 19.6), (-2.2, 19.6), (-1.2, 21.2), (0, 21.3), (.6, 22), (1, 24.4), (2.2, 24.5), (2.75, 27), (2.75, 29.7), (1.6, 29.3), (.35, 28.9), (-.35, 28.9), (-1.6, 29.3)]) & (p[:, 1] < -.6 - 1.9 * (p[:, 2] < 27.5) - .6 * (p[:, 2] < 24))


def b2_mohawk(p): return (np.abs(p[:, 0]) < 1.55) & (near(p, (0, .1, 30.1)) > 2.72) & (p[:, 2] > 30.4 + .35 * np.maximum(-p[:, 1], 0)) & (p[:, 1] < 7) & ~((p[:, 1] > 4.8) & (np.abs(p[:, 0]) > .95) & (p[:, 2] < 33.4))


def b2_head(p):
    x, y, z = p.T; ball_ = (near(p, (0, -.4, 30.2)) < 3.7) & (np.abs(x) < 3.1) & (y < 3.4); return np.maximum(np.maximum(ss(z, 27.6, 29.2) * ball_, b2_mohawk(p) * 1.), b2_beard(p) * ss(z, 21, 27.5))


def be_legs(n, p, r, W, I):
    x, y, z = p.T; return Zo(p, "suit").on(shell(p, r, (4.55, -2.65, 9.05), .9), "plate").on(shell(p, r, (5.45, -1.45, 13.65), 1.), "plate").on(z < 3.35, "leather").on((z < 3.3) & (y < -1.2), "plate").on(z < .9, "black").out()


def core_arm(W, p, I, J, s): c = chain(p, [J[k + s] for k in ("uarm", "farm", "hand")], 2.4)[:, :2]; W[:] = 0; W[:, I("uarm" + s)] = c[:, 0]; W[:, I("farm" + s)] = 1 - c[:, 0]


def b2_zones(n, p, r, W, I):
    if n[:4] == "core": return Zo(p, "skin").out()
    x, y, z = p.T; a = np.abs(x); hd = near(p, (0, -.4, 30.2)) < 3.4
    q = Zo(p, "skin").on(z < 19.7, "leather").on(z < 17.35, "suit").on((a < 1.85) & (y < -3.6) & (z > 17) & (z < 19.75), "bone").on(((np.abs(a - 4.7) < .65) & (z > 17.2) & (z < 19.7)), "steel")
    q.on(((z > 19.7) & (z < 20.9) & ((a > 4) | (y > 2.6))) | ((z > 19.7) & (z < 22.4) & (y > 3.9)) | (near(np.c_[a, y, z], (3.9, -3.2, 21.1)) < .95), "black")
    q.on((y < -3) & (np.minimum.reduce([np.hypot(x + 1.4, z - 20.6) - .75, np.hypot(x - .8, z - 20.2) - .5, np.hypot(x - 1.1, z - 21) - .4, np.hypot(x - 2.85, z - 20.6) - .45, np.hypot(x, z - 21.3) - .4]) < 0), "steel")
    pk = (y > 3.55) & (sum(W[:, I(k + s)] for k in ("uarm", "farm") for s in "LR") < .1); q.on(pk & (z > 22.4) & (z < 29.6), "plate").on(pk & (z > 22.4) & (z < 24.2), "black").on(pk & (z > 23) & (z < 29.4) & (a > 4.4), "steel")
    q.on(~hd & ~b2_mohawk(p) & (((z > 28.3) & (a > 2.9)) | ((z > 29.3) & (y > 2.4))), "black").on(near(np.c_[a, y, z], (5.9, 1, 28.1)) < 1.05, "steel")
    q.on(near(p, (6.7, -6.1, 24.1)) < .62, "steel").on(near(p, (-10.8, 2.2, 23.4)) < .75, "steel").on(near(p, (8.6, -1, 22)) < .6, "steel")
    q.on(b2_beard(p) | b2_mohawk(p), "hair").on((y < -2.2) & (a > .35) & (a < 1.8) & (np.abs(z - 31.05 - .25 * (a - .9)) < .24), "hair"); return q.on((a < 1.15) & (a > .4) & (y < -2.05) & (np.abs(z - 30.45) < .22), "bone").out()


AXU = unit((-.906, .345, .246)); AXE_ = unit((-.288, -.927, .239)); AXG = np.array((-4.87, -7.71, 21.65))
BLADES = lambda p: ((p - AXG) @ AXE_, (p - AXG) @ AXU)


def ax_fist(p, r, s): return shell(p, r, kits_place(dict(R=(-1.95, .2, 8.8), L=(12.4, -1.5, 4.1))[s], BESERK["axe"]), 1.2, False)


def be_axe(n, p, r, W, I):
    if n[:4] == "fist": return Zo(p, "leather").out()
    e, u = BLADES(p); return Zo(p, "steel").on((u > 8.2) & (np.abs(e) < 1.75), "plate").on(u < 5.5, "leather").on((u > 3) & (u < 8.2) & (np.abs(e) < 1.3), "black").on(u < -7.2, "plate").out()


BE_CLIPS = ["idle_1_sword", "idle_2_sword", "idle_4_sword", "daemonhammer_run_1", "daemonhammer_melee_1", "daemonhammer_melee_2", "daemonhammer_melee_3", "idle_firing_sword", "die_1", "die_2"]
BE_BODY = dict(hipx=.12, waist=(40, 41), legr=(4.2, 5., 4.4), footr=4.4, hipb=2.2, kneeb=2.2, swing=.3, tear=.05, small=.35, padr=9)
BESERK["torso"].update(weights=bare("beserk", BEJ, b2_head, (11.5, 9.8), lambda p: (np.hypot((p[:, 0] - .1) / 5.35, (p[:, 1] - .4) / 4.4) < 1 + .26 * ss(p[:, 2], 22.4, 21.6)) & (p[:, 2] < 24) | (p[:, 2] < 20.4)), tris=1.5, tear=.2, lowcut=apart("beserk", .35))
BESERK["core"] = dict(file=BE + "plug_trunk.stl", role="chest", turns=[], tris=.4, alone=True, weights=lambda W, p, r, I, side, put: (W.__setitem__(slice(None), 0), W.__setitem__((slice(None), I("chest")), ss(p[:, 2], 18, 22.5)), W.__setitem__((slice(None), I("pelvis")), 1 - ss(p[:, 2], 18, 22.5))))
BESERK["coreL"] = dict(file=BE + "plug_armL.stl", role="chest", turns=[], tris=.4, alone=True, weights=lambda W, p, r, I, side, put: core_arm(W, p, I, BEJ, "L"))
BESERK["coreR"] = dict(file=BE + "plug_armR.stl", role="chest", turns=[], tris=.4, alone=True, weights=lambda W, p, r, I, side, put: core_arm(W, p, I, BEJ, "R"))
_be = {"body": be_legs, "torso": b2_zones, "axe": be_axe, "fistL": be_axe, "fistR": be_axe, "core": b2_zones, "coreL": b2_zones, "coreR": b2_zones}


def be_clips(c):
    two_hands(c, "weapon_daemon_hammer", BEJ, AXG, AXU, AXG + 12.5 * AXU, (-.524, -1.186, 2.007), (-9.5, 7), hold=("idle_1_sword", "idle_2_sword", "idle_4_sword", "idle_firing_sword"), let=("die_1", "die_2")); on_floor(c)


KITS["beserk"] = dict(BE_BODY, extra={"fistR": ("handR", "bip01 r hand")}, rig="chaplain", sc=.084, budget=21000, size=.76, parts=BESERK, J=BEJ,
    hold={"R": dict(tip=tuple(AXU), edge=tuple(AXE_), rtip=(.058, -.607, .793), redge=(0, -.794, -.608), bone="weapon_daemon_hammer", line=((0, 0, 0), (0, 0, 1)), grip=(0, 0, 0), keep=lambda p: p[:, 0] > 999)},
    zones=lambda n, p, r, W, I: _be[n](n, p, r, W, I), clips=BE_CLIPS, clipmake=be_clips,
    map={"idle": BE_CLIPS[:3], "move": ["daemonhammer_run_1"], "melee": BE_CLIPS[4:7], "fire": ["idle_firing_sword"], "die": ["die_1", "die_2"], "height": None})

_b3 = seat(BE + "Body_-_Pose_3.stl", "chest", (.18, -7.83, 9.47), HIP)
_w3 = {k: laid(p) + _b3["off"] for k, p in dict(R=(-9.48, -2.54, 11.7), L=(8.93, .61, 16.83)).items()}


def swing_to(a, b, before=LAY):
    """turns that lay the part and then bring direction a onto b the short way"""
    a, b = unit(a), unit(b); v = np.cross(a, b); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); R = np.eye(3) + K + K @ K / (1 + a @ b); d = np.degrees
    return before + [("X", d(np.arctan2(R[2, 1], R[2, 2]))), ("Y", d(np.arcsin(-R[2, 0]))), ("Z", d(np.arctan2(R[1, 0], R[0, 0])))]


def hose_way(p, start, step=.7, wide=1.25):
    """share of the way along a hose for each of its points, walked from the end at start"""
    c = [np.array(start, float)]; left = np.ones(len(p), bool); w = np.zeros(len(p)); d = None
    for k in range(400):
        q = left & (near(p, c[-1]) < wide); w[q] = k; left &= ~q; f = p[left]
        if not len(f): break
        n = near(f, c[-1]); g = f[n < n.min() + .55]; m = g.mean(0); c.append(c[-1] + unit(m - c[-1]) * min(step, np.linalg.norm(m - c[-1])))
        if n.min() > 4: break
    w[left] = k; return w / max(w.max(), 1)


HOSE = {}


def hose_to(name, fist, port):
    """bends the hose of a power fist (second piece of the part) so that its far end reaches the pack"""
    def f(a, r):
        a = a.copy(); q = r == 1; h = a[q]; first = h[near(h, fist).argmin()]; t = hose_way(h, first); end = h[t > .985].mean(0); print("PART hose", name, "end", end.round(1).tolist(), "to", port); a[q] = h + ss(t, .1, 1)[:, None] * (np.array(port) - end); HOSE[name] = (a[q], t); return a
    return f


def with_hose(name, s):
    """the fist on the hand, the hose shared between hand and trunk along its way"""
    def f(W, p, r, I, side, put):
        q = r == 1; t = hose_way(p[q], p[q][near(p[q], G3J["hand" + s]).argmin()]); W[:] = 0; W[:, I("hand" + s)] = 1; W[q, I("hand" + s)] = 1 - ss(t, .08, .92); W[q, I("chest")] = ss(t, .08, .92)
    return f


G3J = dict(BEJ, chest=(0, .8, 22.8), neck=(-.1, 1.1, 27.8), head=(-.1, .4, 29.4), uarmL=(5.4, .9, 26.2), farmL=(8, -1.1, 24.5), handL=tuple(_w3["L"]), tipL=tuple(_w3["L"] + 6 * unit((.167, -.951, .258))), uarmR=(-5.1, 1.3, 25.8), farmR=(-7.6, 2, 22), handR=tuple(_w3["R"]), tipR=tuple(_w3["R"] + 6 * unit((-.661, -.748, .057))))
BODY = {"body": BESERK["body"], "torso": dict(_b3)}
GAUNT = dict(BODY, fistL=seat(BE + "Power_Fist_-_Pose_2_-_Left.stl", "handL", (-.7, .85, 21.48), _w3["L"], swing_to((-.203, -.977, -.069), (.167, -.951, .258)), fix=hose_to("L", _w3["L"], (3.2, 8.9, 26.7)), weights=with_hose("L", "L")),
             fistR=seat(BE + "Power_Fist_-_Pose_2_-_Right.stl", "handR", (-.46, 1.37, 13.34), _w3["R"], swing_to((-.698, -.715, -.039), (-.661, -.748, .057)), fix=hose_to("R", _w3["R"], (-2.7, 8.6, 25)), weights=with_hose("R", "R")))


def b3_beard(p): x, y, z = p.T; return poly(x, z, [(-2.4, 30), (-2.6, 28), (-2, 26.5), (-2.2, 22.5), (-2.7, 17), (-1, 17), (.7, 19.6), (1.7, 22.4), (2.9, 25), (3.3, 27.5), (2.5, 29.8), (1.6, 29.2), (.5, 29), (-.6, 29.2), (-1.6, 29.6)]) & (y < np.interp(z, (17.5, 20.3, 23, 26.7, 29.7), (-5.1, -4.5, -4.1, -3.2, -.4)))


def b3_head(p): x, y, z = p.T; return np.maximum(ss(z, 27.6, 29.2) * ((near(p, (-.1, -.2, 30.2)) < 3.7) & (np.abs(x + .1) < 3.1) & (y < 3.1)), b3_beard(p) * ss(z, 19, 27.5))


def g3_fist(p, s): u = unit(np.subtract(G3J["tip" + s], G3J["hand" + s])); return (p - G3J["hand" + s]) @ u


def b3_zones(n, p, r, W, I):
    x, y, z = p.T; a = np.abs(x)
    if n[:4] == "core": return Zo(p, "skin").out()
    if n[:4] == "fist": t = g3_fist(p, n[4]); return Zo(p, "plate").on(t < -.6, "black").on(t > 6, "steel").on(r == 1, "black").on((r == 1) & (near(p, G3J["hand" + n[4]]) < 5), "steel").out()
    hd = near(p, (-.1, -.2, 30.2)) < 3.3; arm = sum(W[:, I(k + s)] for k in ("uarm", "farm") for s in "LR")
    q = Zo(p, "skin").on(z < 19.7, "leather").on(z < 17.35, "suit").on((x > -.2) & (x < 1.8) & (y < -4) & (z > 17) & (z < 19.75), "bone").on((np.abs(a - 4.7) < .6) & (z > 17.2) & (z < 19.7), "steel")
    q.on(((z > 19.7) & (z < 20.9) & ((a > 4) | (y > 2.6))) | ((z > 19.7) & (z < 22.4) & (y > 3.9)) | (near(np.c_[a, y, z], (3.9, -3.2, 21.1)) < .95), "black")
    pk = (y > 3.55) & (arm < .1); q.on(pk & (z > 22.4) & (z < 29.6), "plate").on(pk & (z > 22.4) & (z < 24.2), "black").on(pk & (z > 23) & (z < 29.4) & (a > 4.4), "steel")
    q.on(~hd & (((z > 28.4) & (a > 2.9)) | ((z > 29.3) & (y > 2.6))), "black").on(near(p, (-3.7, -3.4, 25.4)) < .7, "steel")
    return q.on(b3_beard(p), "hair").on((y < -2) & (a > .35) & (a < 1.8) & (np.abs(z - 30.95 - .2 * (a - .9)) < .22), "hair").out()


GAUNT["torso"].update(weights=bare("beserk_gauntlet", G3J, b3_head, (10.2, 9.5), lambda p: b3_beard(p) | (np.hypot((p[:, 0] - .1) / 5.35, (p[:, 1] - .2) / 4.4) < 1 + .26 * ss(p[:, 2], 22.4, 21.6)) & (p[:, 2] < 24) | (p[:, 2] < 20.4)), tris=1.5, tear=.2, lowcut=apart("beserk_gauntlet", .35))
GAUNT["core"] = dict(BESERK["core"])
GAUNT["coreL"] = dict(file=BE + "plug3_armL.stl", role="chest", turns=[], tris=.4, alone=True, weights=lambda W, p, r, I, side, put: core_arm(W, p, I, G3J, "L"))
GAUNT["coreR"] = dict(file=BE + "plug3_armR.stl", role="chest", turns=[], tris=.4, alone=True, weights=lambda W, p, r, I, side, put: core_arm(W, p, I, G3J, "R"))
G3C = ["idle_1", "run_1", "melee_1", "melee_2", "die_side"]
KITS["beserk_gauntlet"] = dict(BE_BODY, rig="possessed", sc=.084, budget=23000, size=.78, parts=GAUNT, J=G3J, zones=lambda n, p, r, W, I: (be_legs if n == "body" else b3_zones)(n, p, r, W, I), clips=G3C, clipmake=lambda c: (borrow(c, "chaplain", "die_1", "die_side"), lie(c, set())),
    map={"idle": ["idle_1"], "move": ["run_1"], "melee": ["melee_1", "melee_2"], "fire": ["idle_1"], "die": ["die_side"], "height": None})


# ---------- High Kahl: body with cloak and pack, head on a ball, arms on round flats, crest with its tongue in the slot of the pack
KA = "kahl/"
KOFF = (-.2, 14.5, 16.3)
_kl = laid(np.array(((6.25, 7.74, 14.88), (-5.75, 7.74, 14.88), (.24, 9.53, 16.85), (.27, 14.3, 8.35)))) + KOFF
KAHL = {
    "body": dict(file=KA + "Body_-_Headless.stl", role="body", off=KOFF),
    "head": seat(KA + "Head_4.stl", "head", (5.326, 7.53, 1.57), _kl[2]),
    "armL": seat(KA + "Left_Arm_-_Axe.stl", "armL", (-4.65, -7.25, 3.85), _kl[0]),
    "armR": seat(KA + "Right_Arm_-_Combi_Handcannon.stl", "armR", (6.3, 5.89, 3.63), _kl[1]),
    "crest": seat(KA + "Big_Crest.stl", "chest", (2.39, 1., 6.3), _kl[3]),
}
KAJ = dict(pelvis=(0, .6, 14.3), spine=(0, .5, 16.5), spine1=(0, .4, 19), chest=(0, .3, 21.5), neck=(0, -1.5, 25.3), head=(0, -2.4, 26.5),
           thighL=(3.5, .6, 14.3), calfL=(7.0, -2.3, 10.4), footL=(9.2, -1.6, 4.6), heelL=(8.7, .2, .22), toeL=(12.1, -7.4, 1.88), thighR=(-3.5, .6, 14.3), calfR=(-7.1, -2.5, 10.2), footR=(-6.2, -1, 4.9), heelR=(-4.9, 1.8, 2.07), toeR=(-10, -3.4, .75),
           uarmL=(7.2, -.4, 24), farmL=(9.7, -3.2, 22.8), handL=(12.4, -6.7, 27.4), tipL=(14.2, -9, 30.4), uarmR=(-6.9, -.4, 24), farmR=(-10, .6, 21.8), handR=(-11.4, -3.9, 18.3), tipR=(-12.4, -7, 15.8))
KTIP, KEDGE = unit((-.18, .233, .955)), unit((.627, -.72, .294)); KFL = np.array((13.6, -8.2, 28.8)); GTIP, GUP = unit((-.342, -.756, -.558)), unit((.059, -.609, .791)); KFR = np.array((-12.3, -6, 16.3))


def sheet(rows, cols, names):
    """weights of a hanging cloth: rows of bones by height (z, falling), columns by x; names[row][col]; above the first row it hangs on the chest"""
    def f(p):
        x, z = p[:, 0], p[:, 2]; out = {}; C_ = np.zeros((len(p), len(cols))); left = np.ones(len(p))
        for i in range(len(cols)): r = ss(x, cols[i], cols[i + 1]) if i + 1 < len(cols) else 0 * x; C_[:, i] = left * (1 - r); left = left * r
        up = ss(z, rows[0] + 1.5, rows[0] - 1.5); out["chest"] = 1 - up
        for i in range(len(rows)): d = ss(z, rows[i + 1] + 1.8, rows[i + 1] - 1.8) if i + 1 < len(rows) else 0 * z; R_ = up * (1 - d); up = up * d; out.update({names[i][k]: R_ * C_[:, k] for k in range(len(cols))})
        return out
    return f


def ka_cloak(p):
    x, y, z = p.T; hi = (np.hypot((x + .1) / 7.6, (y + 1) / 4.7) > 1.06) & (y > -2.2) & (z >= 13.5) & (z < 19.5); return hi | ((z < 13.5) & ((y > 3.6) | ((np.abs(x) > 9.4) & (y > .8) & (z > 9))))


KCLOTH = [[f"cl{r}{c}" for c in "RML"] for r in "234"]
_kd = sheet((19, 13.5, 8.5), (-7, 0, 7), KCLOTH)


def ka_body(W, p, r, I, side, put):
    m = ka_cloak(p); W[m] = 0
    for k, w in _kd(p[m]).items(): W[np.nonzero(m)[0], I(k)] = w


def arm_with(J, s, held, padat, padr, blend=1.2):
    """an armoured arm and what its fist holds: held(p) weapon, pad: within padr of padat"""
    def f(W, p, r, I, side, put):
        c = chain(p, [J["uarm" + s], J["farm" + s], J["hand" + s]], blend); W[:] = 0; n = ss(near(p, J["hand" + s]), 5.4, 6.6); c[:, 0] += c[:, 2] * n; c[:, 2] *= 1 - n
        for k, w in zip(("uarm", "farm", "hand"), c.T): W[:, I(side(k + s))] = w
        pd = ss(near(p, padat), padr + .3, padr - .3) * (c[:, 1] + c[:, 2] < .5); W *= (1 - pd)[:, None]; W[:, I(side("pad" + s))] += pd; put(held(p), side("hand" + s))
    return f


def ka_axe(p): q = (p - KFL) @ KTIP; o = np.linalg.norm(np.cross(p - KFL, KTIP), axis=1); return ((q > 2.2) & ((q > 6) | ((p - KFL) @ KEDGE > -4))) | ((q < -1.9) & (p[:, 0] > 12.3 + .12 * (p[:, 2] - 24)) & (p[:, 1] < -5)) | ((o < .85) & (np.abs(q) < 2.3))
def ka_gun(p): b, u = (p - KFR) @ GTIP, (p - KFR) @ GUP; return (b > 1.7) | ((u > 1.75) & (b > -4.6) & (p[:, 1] < -4.4)) | ((u < -2.4) & (b > -1.2))


KAHL["body"].update(weights=ka_body, tris=1.1)
KAHL["armL"].update(weights=arm_with(KAJ, "L", ka_axe, (8.6, .3, 26.2), 3.9)); KAHL["armR"].update(weights=arm_with(KAJ, "R", ka_gun, (-8.6, -.4, 25.4), 3.6))


def tube(p, pts): return np.min([rod(p, a, b)[0] for a, b in zip(pts, pts[1:])], axis=0)


KHOSE = [(3.2, -7.2, 24.6), (5.2, -8.1, 22.8), (7.2, -7.2, 21), (8.8, -5, 19.6), (9.6, -1.1, 18.7), (9.2, 3, 19.6), (7.8, 6.3, 21.8)]


def ka_zones(n, p, r, W, I):
    x, y, z = p.T; a = np.abs(x); q = Zo(p, "plate")
    if n == "head":
        beard = poly(y, z, [(-4, 28.5), (-4.5, 28.4), (-5.2, 27.6), (-6.2, 27.4), (-7.6, 27.1), (-7.6, 23), (-4.9, 23), (-4.4, 25.5), (-4.1, 27)]) & ~((a < .6) & (y < -6) & (z > 26.9)); knot = poly(y, z, [(-2.2, 30.1), (-2.5, 30.5), (-4, 30.95), (-5.6, 30.65), (-6.2, 30), (-7, 30), (-7, 33), (-1.8, 33)]) & (a < 1.45)
        return Zo(p, "skin").on(beard | knot, "hair").on((a > .35) & (a < 1.7) & (y < -5.2) & (np.abs(z - 29.25 - .3 * a) < .22), "hair").out()
    if n == "crest": return q.on((z > 29) & (a < 20), "steel").on((z > 30.4) & (np.abs(x - .07) < 7.9), "bone").on(((z < 27.6) & (np.abs(x - .07) > 7)) | (np.abs(x - .07) > 11.2), "hair").out()
    if n == "armL": t = (p - KFL) @ KTIP; e = (p - KFL) @ KEDGE; ax = W[:, I("handL")] > .5; return q.on(ax, "leather").on(ax & (t > 6.6), "plate").on(ax & (t > 3.2) & (e > 1.3), "steel").on(ax & (t > 8.5) & (e < -1.3), "steel").out()
    if n == "armR": b, u = (p - KFR) @ GTIP, (p - KFR) @ GUP; g = ka_gun(p); return q.on((W[:, I("handR")] > .5), "leather").on(g, "plate").on(g & (b > 9), "steel").on(g & (u < -.6), "black").out()
    c = ka_cloak(p) | ((z >= 19) & (y < 4.3) & ((a > 5.2) | (z > 26))); pk = (np.hypot(y - 6.2, z - 28.4) < 4.35) | (np.hypot(y - 7.3, z - 22.4) < 3.2) | ((y > 4.3) & (z > 19.4))
    q.on(z < 4.4, "leather").on(z < 1.2, "black").on((z < 14) & (z > 4.4) & ((y > -1) | (z < 6.2)), "suit").on(c, "suit").on((np.hypot(x, y + 1) < 3.7) & (z > 24.4) & (z < 30), "black")
    b1 = poly(y, z, [(-6.3, 27.3), (-1.3, 20.1), (2.7, 15.2), (5.4, 12.9), (7.2, 9.3), (9.4, 3.8), (7.5, 3.8), (5.9, 8.4), (4.5, 11.1), (1.4, 13.8), (-2.7, 18.3), (-7, 24.6)]) & (-x > np.interp(z, (4.4, 5.9, 9.6, 14.3, 18.3, 19.5), (12.6, 12, 10.5, 8.8, 7.6, 5)))
    b2 = poly(y, z, [(-5.4, 23.3), (0, 17), (3.6, 14.3), (8.1, 9.3), (11, 5), (9.7, 3.9), (7.2, 7.5), (2.7, 12.9), (-.9, 16.1), (-5.4, 21.5)]) & (x > np.interp(z, (4.4, 9.6, 13.6, 17, 19), (11.4, 9, 8.1, 7.3, 5)))
    return q.on(c & (b1 | b2), "bone").on(pk & (a < 7), "plate").on(pk & ((z < 24) | (a > 4.9)), "steel").on(rod(p, (-6.9, -5.4, 20.8), (-7.3, -2, 16.8))[0] < 1.05, "steel").on((a < 1.9) & (y < -4.6) & (z > 14.6) & (z < 18.2), "bone").on(tube(p, KHOSE) < 1.3, "black").out()


CLOAKED = {"bip01 l hand", "bip01 r hand"} | {f"bone0{r}_{b}_cloak" for r in "234" for b in ("l", "mid", "r")}
GMCLOAK = {f"bone0{r}_{b}_cloak": f"bone_cloak_{g}_0{int(r) - 1}" for r in "234" for b, g in (("l", "left"), ("mid", "midl"), ("r", "righ"))}
_kx = {f"cl{r}{c}": ("chest", f"bone0{r}_{b}_cloak", (g * 8, y0 + (1.4 if c == "M" else 0), z)) for r, y0, z in (("2", 1.5, 19), ("3", 3.8, 13.5), ("4", 6.5, 8.5)) for c, b, g in (("R", "r", -1), ("M", "mid", 0), ("L", "l", 1))}
KITS["high_kahl"] = dict(rig="inquisitor", sc=.072, hipx=.10, budget=27000, size=1.12, parts=KAHL, J=KAJ, extra=_kx, padbone={"L": "force_commander_shoulder_pad_l", "R": "force_commander_shoulder_pad_r"},
    hold={"L": dict(tip=tuple(KTIP), edge=tuple(KEDGE), rtip=(.012, -.727, .687), redge=(0, -.687, -.727), **LOOSE), "R": dict(tip=tuple(GTIP), edge=tuple(GUP), rtip=(-.37, -.925, -.1), redge=(-.04, -.09, .995), **LOOSE)},
    waist=(15.5, 20), legr=(4.3, 4.6, 4.2), footr=5, hipb=2.6, kneeb=2.6, swing=.2, tear=.08, small=.5, cloth=lambda q, s, J: ka_cloak(q) * 1., zones=ka_zones,
    clips=["idle_1", "idle_2", "idle_3", "run_1", "melee_1", "melee_2", "melee_3", "idle_fire", "die_kneel"], clipmake=lambda c: (level(c, "idle_fire", "R", (-.37, -.925, -.1)), borrow(c, "grandmaster", "die_02", "die_kneel", SPINE1, GMCLOAK), settle(c, ["die_kneel"], CLOAKED, .52, 24), lie(c, CLOAKED)),
    map={"idle": ["idle_1", "idle_2", "idle_3"], "move": ["run_1"], "melee": ["melee_1", "melee_2", "melee_3"], "fire": ["idle_fire"], "die": ["die_kneel"], "height": None})


# ---------- Grimnyr: body, robe, staff in one piece; cloak on the shoulders
GR = "grim/"
PALETTE.update(cloth=((34, 39, 46), (108, 119, 132), 0., .50, .84), grey=((96, 90, 84), (222, 216, 206), 0., .50, .74))          # woven cloth in the first army colour; an old man's hair
SHARE.update(cloth=(1, 0, 0), grey=(0, 0, 0))
GOFF = (-17, 18, -16.37)
GRJ = dict(pelvis=(0, -3.4, 15), spine=(0, -3.2, 18), spine1=(.1, -3, 20.6), chest=(.2, -2.8, 23.2), neck=(.3, -2.4, 27), head=(.4, -3.2, 28.6),
           thighL=(2.6, -4.4, 15), calfL=(6.6, -7.9, 10.6), footL=(8.9, -6.6, 5.9), heelL=(7.6, -4.6, 2.9), toeL=(11.2, -12.9, 3.7), thighR=(-2.6, -3, 15), calfR=(-4.3, -4, 9.6), footR=(-3.7, -1.2, 4.2), heelR=(-2.6, 1.2, 0), toeR=(-6.2, -4.7, 0),
           uarmL=(5.8, -2, 25.6), farmL=(10.2, -2.2, 21.9), handL=(12.2, -6, 21.2), tipL=(13.4, -8.4, 21), uarmR=(-6.2, -1.8, 25.8), farmR=(-9.6, -6.5, 25.2), handR=(-11.4, -11.3, 29), tipR=(-12.8, -13.8, 32.1))
GSA, GSU = np.array((13.78, .9, 5.3)), unit((-.06, -.452, .89))


def mids(p, r):
    """middle of every piece of a part, for each of its points"""
    n = int(r.max()) + 1; o = np.argsort(r, kind="stable"); k = np.searchsorted(r[o], np.arange(n)); return ((np.minimum.reduceat(p[o], k) + np.maximum.reduceat(p[o], k)) / 2)[r], (np.maximum.reduceat(p[o], k) - np.minimum.reduceat(p[o], k))[r]


def gr_staff(p): t = (p - GSA) @ GSU; o = np.linalg.norm(p - GSA - t[:, None] * GSU, axis=1); return (o < 1.12) | ((t > 22.5) & (o < 3.1)) | ((t > 19.5) & (o < 1.9) & (p[:, 1] < -9)), t, o


def gr_legs(p): return np.minimum.reduce([rod(p, GRJ["thigh" + s], GRJ["calf" + s])[0] for s in "LR"] + [rod(p, GRJ["calf" + s], GRJ["foot" + s])[0] for s in "LR"])


def gr_body(W, p, r, I, side, put):
    x, y, z = p.T; m, e = mids(p, r); W[:] = 0; mx, my, mz = m.T; t = ss(z, 16.5, 21); W[:, I("chest")] = t; W[:, I("pelvis")] = 1 - t
    # boots and shins: rigid on their bones
    foot = {s: (np.minimum(rod(p, GRJ["foot" + s], GRJ["heel" + s])[0], rod(p, GRJ["heel" + s], GRJ["toe" + s])[0]) < 3.4) & (z < GRJ["foot" + s][2] + .9) for s in "LR"}
    robe = (z < 17) & (y < 6); xc = np.interp(z, (4, 10, 15), (2.6, 1.4, 0)); g = ss(x - xc, -3.4, 3.4); f = ss(z, 16, 9.5) * (.9 - .35 * ss(y, -3.5, 1.5)); k = ss(z, 9.5, 4.5) * .45
    for s, h in (("L", g), ("R", 1 - g)): q = robe * f * h; W[:, I("pelvis")] -= q * W[:, I("pelvis")]; W[:, I("thigh" + s)] += q * (1 - k); W[:, I("calf" + s)] += q * k
    for s in "LR":
        c = foot[s] | ((rod(p, GRJ["calf" + s], GRJ["foot" + s])[0] < 2.35) & (z < GRJ["foot" + s][2] + 2.4)); W[c] = 0; w = ss(z[c], GRJ["foot" + s][2] + .9, GRJ["foot" + s][2] - .9); W[c, I("foot" + s)] = w; W[c, I("calf" + s)] = 1 - w
    hd = (near(m, (.5, -3.4, 28.6)) < 7.5) & (my < -1.1) & (mz > 25) & (e[:, 2] < 14) & (e[:, 0] < 13.5); hw = hd * ss(z, 23.6, 27.6); bd = (near(m, (.6, -6, 24)) < 3.6) & (my < -5) & (z > 17.5) & (y < -3.8); hw = np.maximum(hw, bd * ss(z, 18.5, 27)); arch = (my > 1.6) & (mz > 25); hw = hw * ~arch
    W *= (1 - hw)[:, None]; W[:, I("head")] += hw
    # arms: sleeve, forearm and hand are pieces of their own
    for s, n in (("L", 1), ("R", -1)):
        a0, a1, a2 = (np.array(GRJ[j + s]) for j in ("uarm", "farm", "hand")); d = np.minimum(rod(p, a0, a1)[0], rod(p, a1, a2 + 4 * unit(a2 - a1))[0])
        q = (mz > 18.3) & (d < 6.2) & ~arch & ((mx * n > 7) | ((mx * n > 5.6) & (e[:, 0] > 3))) & (y < 4.2) if n < 0 else (mz > 18.3) & (d < 5) & ~arch & (mx > 6.4) & (y < 4.2)
        c = chain(p, [a0, a1, a2], 1.3); slv = (mx * n > 6) & (e[:, 0] > 6) & (e[:, 2] > 5); w = q * np.maximum(ss(x * n, 4.2, 6.8), slv * ss(z, 25.4, 23.6)); W *= (1 - w)[:, None]
        for k_, v in zip(("uarm", "farm", "hand"), c.T): W[:, I(side(k_ + s))] += w * v
        mt = (np.abs(m[:, 0]) < 2) & (e[:, 0] > 12) & (mz > 22) & (e[:, 2] < 10); w = mt * ss(x * n, 4.5, 8.5) * .6 * ss(z, 20, 23); W *= (1 - w)[:, None]; W[:, I(side("uarm" + s))] += w          # mantle
    st, t, o = gr_staff(p); put(st & (mx > 9.5), side("handL")); W[(mx > 11.6) & (mz > 18) & (mz < 24) & (e[:, 2] < 4)] *= 1


def gr_cloak(W, p, r, I, side, put): t = ss(p[:, 2], 22, 8); W[:] = 0; W[:, I("chest")] = 1 - .5 * t; W[:, I("pelvis")] = .5 * t


def gr_long(p, r):
    """the staff reaches the ground when he stands upright: its lower end is drawn out"""
    st, t, o = gr_staff(p); q = st & (t < 13) & (p[:, 0] > 11); p = p.copy(); p[q] += (np.minimum(t[q] - 13, 0) * .42)[:, None] * GSU; return p


def gr_zones(n, p, r, W, I):
    x, y, z = p.T
    if n == "cloak": return Zo(p, "suit").on(z > 27.3, "bone").out()
    m, e = mids(p, r); mx, my, mz = m.T; st = (W[:, I("handL")] > .5) & gr_staff(p)[0]; t = gr_staff(p)[1]; arch = (my > 1.6) & (mz > 24.6) | (mz > 35) & (mx < 6); hd = W[:, I("head")] > .3; small = e.max(1) < 2.6
    q = Zo(p, "cloth").on(W[:, I("footL")] + W[:, I("footR")] > .4, "leather").on(z < .7, "black").on((mz > 21) & (e[:, 0] > 17), "suit").on((mz > 15.4) & (mz < 18) & (e[:, 0] > 8) & (e[:, 2] < 4), "leather")
    q.on((mz < 17.4) & (e.max(1) < 5) & (mz > 11) & (np.abs(mx) > 4), "leather").on(small & (mz < 10) & (mz > 4.4) & (np.abs(my + 2) < 9) & (gr_legs(p) > 1.5), "bone").on((my < -4.5) & (np.abs(mx - .5) < 5) & (e[:, 2] > 10) & (mz > 8) & (mz < 12), "suit")
    q.on(((W[:, I("handR")] > .5) & (z > 28.6)), "skin").on((W[:, I("handL")] > .5) & ~st, "leather").on(hd, "suit").on(hd & small, "bone").on(hd & (near(p, (.4, -5.2, 29.6)) < 2.75) & (y < -4.2), "skin")
    q.on((mz > 20.5) & (mz < 27) & (my < -5) & (np.abs(mx - .5) < 2.6) & (e[:, 2] > 2.2) & (y < -3.6), "grey").on(hd & small & (my < -4) & (np.abs(mz - 30.6) < .5) & (e.max(1) < 1.25), "glow")
    q.on(arch, "plate").on(arch & (mz > 30.5) & (e[:, 2] > 6) & (e[:, 0] < 2.6), "bone").on(arch & (mz > 38) & (e[:, 1] < 7), "steel").on(arch & (e.max(1) < 1.3) & (mz > 39), "glow")
    return q.on(st, "leather").on(st & ((t < 1.2) | (np.abs(t - 21) < 1.4)), "steel").on(st & (t > 22.4), "steel").on(st & (t > 27.5), "glow").out()


GRIM = {"body": dict(file=GR + "Hrafnagud_Male.stl", role="body", off=GOFF, weights=gr_body, fix=gr_long, tris=2.6, tear=.2),
        "cloak": dict(file=GR + "Cloak.stl", role="chest", off=GOFF, weights=gr_cloak, alone=True)}


def sculpted(ctx, clips, sides="LR", sway=0.):
    """In these clips the arms (and what they hold) keep the maker's pose before the chest."""
    import bpy
    from mathutils import Matrix
    arm, sc, A, B = ctx["arm"], ctx["sc"], ctx["A"], ctx["B"]; aw = np.array(arm.matrix_world); ai = np.linalg.inv(aw)
    def M4(k): m = np.eye(4); m[:3, :3], m[:3, 3] = A[k]; return m
    for n in clips:
        a = ctx["acts"][n]; ctx["use"](a); f0, f1 = [int(round(x)) for x in a.frame_range]; ch = arm.pose.bones[B["chest"]]; cr = np.linalg.inv(aw @ np.array(ch.bone.matrix_local)); C_ = []
        for f in range(f0, f1 + 1): sc.frame_set(f); C_.append(aw @ np.array(ch.matrix) @ cr @ M4("chest"))
        for f, C in zip(range(f0, f1 + 1), C_):
            sc.frame_set(f)
            for s in sides:
                for k in ("uarm", "farm", "hand"):
                    b = arm.pose.bones[B[k + s]]; m = C @ np.linalg.inv(M4(k + s)) @ aw @ np.array(b.bone.matrix_local); m[:3, :3] = np.array(Matrix(m[:3, :3].tolist()).to_quaternion().to_matrix()); b.rotation_mode = "QUATERNION"; b.matrix = Matrix((ai @ m).tolist()); bpy.context.view_layer.update(); b.keyframe_insert("rotation_quaternion", frame=f); b.keyframe_insert("location", frame=f)


def gr_clips(c): sculpted(c, ["gk_idle_1", "gk_idle_2", "gk_idle_3", "gk_run_1"], "L"); sculpted(c, ["gk_idle_firing_1"]); borrow(c, "grandmaster", "die_02", "die_kneel", SPINE1); settle(c, ["die_kneel"], {"bip01 l hand"}, .52, 24); lie(c, {"bip01 l hand"})


GRC = ["gk_idle_1", "gk_idle_2", "gk_idle_3", "gk_run_1", "gk_sword_melee_1", "gk_sword_melee_2", "gk_sword_melee_3", "gk_idle_firing_1", "die_kneel"]
KITS["grimnyr"] = dict(rig="librarian", bones=dict(neck="bip01 head", head="bip01 head2"), sc=.068, hipx=0, budget=26000, size=1., parts=GRIM, J=GRJ,
    hold={"L": dict(tip=tuple(GSU), edge=unit((-.9, -.2, -.16)), rtip=(.059, -.995, -.08), redge=(-1, -.059, 0), **LOOSE)},
    waist=(16.5, 21), padr=20, tear=.09, small=.35, legr=(3, 3, 3), zones=gr_zones, clips=GRC, clipmake=gr_clips,
    map={"idle": GRC[:3], "move": ["gk_run_1"], "melee": GRC[4:7], "fire": ["gk_idle_firing_1"], "die": ["die_kneel"], "height": None})


# ---------- Iron-master: everything but the head in one file, printed leaning back
IR = "iron/"; UPR = [("X", 28.55)]; IOFF = np.array((-1.6, 12.2, -1.5))                    # split_iron.py cuts the body file into its closed pieces first
io = lambda *p: tuple(np.add(p, IOFF).round(3).tolist())
IRJ = dict(pelvis=io(1.6, -11.8, 16), spine=io(1.6, -12, 18.5), spine1=io(1.6, -12.2, 21), chest=io(1.6, -12.4, 23.5), neck=io(1.5, -16, 27.3), head=io(1.5, -15.4, 28.6),
           thighL=io(4.6, -12.2, 16), calfL=io(8.2, -14, 10.6), footL=io(7.4, -13.8, 6.6), heelL=io(6.9, -11.4, 2.27), toeL=io(10, -18.4, 3.35), thighR=io(-1.4, -11.8, 16), calfR=io(-3.9, -12.4, 9.8), footR=io(-2.7, -10.6, 5), heelR=io(-1.4, -8.4, 1.5), toeR=io(-5.8, -15, 1.5),
           uarmL=io(7.7, -11.4, 26.4), farmL=io(11.3, -13.9, 25.6), handL=io(13.1, -18.8, 25.2), tipL=io(13.5, -22, 25), uarmR=io(-4.4, -11.4, 26.4), farmR=io(-10.6, -11.3, 25), handR=io(-12.7, -14.4, 29.3), tipR=io(-13.4, -15.6, 32))
IST, IED = unit((.059, .001, -.998)), (0, -1, 0); IGT = unit((-.288, -.398, .871)); IGU = np.array((2.6, .5, 0)); IGU = unit(IGU - IGT * (IGU @ IGT))
_ic = sheet((17, 12.5, 7.5), (-7, 0, 7), KCLOTH)


def ir_cloth(m):
    def f(W, p, r, I, side, put):
        q = m(p, r); W[:] = 0; W[:, I("chest")] = 1
        if q.any():
            W[q] = 0
            for k, w in _ic(p[q]).items(): W[np.nonzero(q)[0], I(k)] = w
    return f


def ir_vest(W, p, r, I, side, put): t = ss(p[:, 2], 14, 18.5); W[:] = 0; W[:, I("chest")] = t; W[:, I("pelvis")] = 1 - t


def ir_gun(p): q = p - IOFF; return (q[:, 2] > 32.9) | ((q[:, 0] > -10.2) & (q[:, 2] > 29.4) & (q[:, 1] < -12.9))
def ir_ham(p): q = p - IOFF; return (q[:, 1] < -21) | (q[:, 2] < 22.4) | (q[:, 0] > 16.8)


IROFF = np.subtract(IRJ["neck"], laid((0, -2.9, 1.65)))


def ir_zones(n, p, r, W, I):
    x, y, z = (p - IOFF).T; a = np.abs(x - 1.6)
    if n == "head":
        X, Z, Y = (p - IROFF).T; Z = -Z; A = np.abs(X); s = .75 * Y + .65 * Z; q = Zo(p, "leather").on((Z > 3.9) & (A < 2.45) & (Y > -1.3) & (Y < 2.5), "skin").on((Z > 2.7) & (Y < -.55) & (Y > -4.6) & ~((Z > 5.9) & (Y > -1.5) & (A < .9)), "hair")
        q.on((Y < -1.9) & (Z < 3.1), "black").on((A > 2.25) & (np.hypot(Y + .3, Z - 2.6) < 1.05), "steel").on((A > 2.2) & (np.abs(.65 * (Y + .3) - .75 * (Z - 2.6)) < .75) & (Y > .4), "steel").on((Y > 1.75) & (s > 4.6) & (Z > 3.8), "steel").on((Y > 2.2) & (s > 6.35), "glow"); return q.out()
    if n == "coat": return Zo(p, "suit").out()
    if n == "legs": return Zo(p, "cloth").on(z < 7.2, "leather").on((z < 5.4) & (y < -13), "plate").on(np.abs(p[:, 2]) < 1.5, "black").on((np.hypot(x + 3.9, z - 9.6) < 2.3) & (y < -14), "plate").on((np.hypot(x - 8.6, z - 11.2) < 2.5) & (y < -15.6), "plate").on((x < -.5) & (y < -14.2) & (z > 11.6), "leather").on((x > 6.5) & (z > 14) & (z < 19) & (y < -13.6), "leather").on(rod(p - IOFF, (5.3, -17.5, 17.5), (6, -18.5, 8.8))[0] < 1.05, "steel").out()
    if n == "vest":
        q = Zo(p, "plate").on(z < 21, "cloth").on((z < 20.9) & (z > 17.9), "leather").on(z < 17.9, "leather").on((a < 1.9) & (z > 18) & (z < 21) & (y < -17), "bone").on((z > 22) & (z < 25.2) & (a > 2.4) & (a < 4.4) & (y < -16.6), "leather").on((np.hypot(x - 1.5, z - 25.4) < 1) & (y < -17.8), "steel")
        q.on((a > 2.9) & (a < 5.6) & (y < -16.7) & (z > 24.4) & (z < 28.6), "black").on(((y > -14.6) & (z > 27.6)) | (z > 29), "bone").on((y > -14.6) & (z > 26.4) & (np.hypot(x - 1.5, y + 13.6) < 3.4) & (z < 31), "black"); return q.on(rod(p - IOFF, (-.4, -17.3, 16), (-.4, -17.3, 9.5))[0] < 1, "steel").out()
    if n == "pack": m, e = mids(p, r); big = r == 0; return Zo(p, "leather").on(big & (z > 30.2), "suit").on(big & ((np.abs(a - 2.9) < .5) & (z > 29.6)), "black").on(~big & (np.abs(m[:, 0]) < 1.2), "steel").on(big & (y > -6.9) & (z > 19) & (z < 30) & (a > 4.9), "steel").out()
    if n == "armR":
        g = W[:, I("handR")] > .5; h = ir_gun(p); t = (p - IOFF - np.array((-14.18, -19.16, 41.57))) @ IGT; u = (p - IOFF - np.array((-14.18, -19.16, 41.57))) @ IGU
        return Zo(p, "cloth").on(g, "leather").on(h, "plate").on(h & (t > 3.2), "steel").on(h & (t < 3.2) & (t > -1), "black").on(h & (u < -2.3), "steel").on(h & (t > 8.2), "glow").out()
    h = ir_ham(p); return Zo(p, "cloth").on(W[:, I("handL")] > .5, "leather").on(h, "steel").on(h & (z < 17.4), "leather").on(h & (z > 18.4) & (z < 22.3), "plate").on(h & (z < 3.4), "steel").on(h & (z > 23.6) & (x < 11), "plate").out()


IRON = {n: dict(file=IR + f"p_{n}.stl", role=ro, turns=UPR, off=tuple(IOFF), **m) for n, ro, m in (("legs", "body", dict(tris=1.)), ("vest", "chest", dict(weights=ir_vest, tris=1.2)), ("coat", "chest", dict(weights=ir_cloth(lambda p, r: p[:, 2] < 19), tris=1.)), ("pack", "chest", dict(weights=ir_cloth(lambda p, r: (r > 0) & (p[:, 2] < 19)), tris=.9)),
        ("armL", "armL", dict(weights=arm_with(IRJ, "L", ir_ham, (0, 0, 99), 1, .5), tris=1., alone=True)), ("armR", "armR", dict(weights=arm_with(IRJ, "R", ir_gun, (0, 0, 99), 1, .5), tris=1.1, alone=True)))}
IRON["head"] = seat(IR + "Head_-_Goggles.stl", "head", (0, -2.9, 1.65), IRJ["neck"], tris=1.8)
_ix = {f"cl{r}{c}": ("chest", f"bone0{r}_{b}_cloak", (g * 8, y0 if c == "M" else 2.5, z)) for r, y0, z in (("2", 4.5, 17), ("3", 6.8, 12.5), ("4", 8.2, 7.5)) for c, b, g in (("R", "r", -1), ("M", "mid", 0), ("L", "l", 1))}


def ir_clips(c):
    level(c, "idle_fire", "R", (-.37, -.925, -.1)); sculpted(c, ["idle_1", "idle_2", "idle_3"]); sculpted(c, ["idle_fire"], "L"); borrow(c, "grandmaster", "die_02", "die_kneel", SPINE1, GMCLOAK); settle(c, ["die_kneel"], CLOAKED, .52, 24); lie(c, CLOAKED)


KITS["iron_master"] = dict(rig="inquisitor", sc=.072, hipx=.06, budget=27000, size=1.03, parts=IRON, J=IRJ, extra=_ix,
    hold={"L": dict(tip=tuple(IST), edge=IED, rtip=(.012, -.727, .687), redge=(0, -.687, -.727), **LOOSE), "R": dict(tip=tuple(IGT), edge=tuple(IGU), rtip=(-.37, -.925, -.1), redge=(-.04, -.09, .995), **LOOSE)},
    waist=(15, 19), legr=(5, 5, 4.6), footr=5, hipb=2.6, kneeb=2.6, swing=.2, tear=.08, small=.5, zones=ir_zones,
    clips=["idle_1", "idle_2", "idle_3", "run_1", "melee_1", "melee_2", "melee_3", "idle_fire", "die_kneel"], clipmake=ir_clips,
    map={"idle": ["idle_1", "idle_2", "idle_3"], "move": ["run_1"], "melee": ["melee_1", "melee_2", "melee_3"], "fire": ["idle_fire"], "die": ["die_kneel"], "height": None})


if __name__ == "__main__":                                              # the hidden bodies behind cut faces
    import os
    D = os.path.join(os.environ.get("KITS", os.path.expanduser("~/.cache/votann")), "kits", BE)
    plug(D + "plug_trunk.stl", [((0, .4, z), (a, 0, 0), (0, b, 0)) for z, a, b in ((18, 4, 3), (20, 4.7, 3.5), (22, 4.8, 3.6), (24, 4.7, 3.4), (26, 4, 2.6), (27, 2.6, 1.8))])
    for s in "LR": plug(D + f"plug_arm{s}.stl", limb([np.add(BEJ["uarm" + s], (0, 0, -.6)), BEJ["farm" + s], np.add(np.multiply(BEJ["hand" + s], .8), np.multiply(BEJ["farm" + s], .2))], 1.35))
    for s in "LR": plug(D + f"plug3_arm{s}.stl", limb([np.add(G3J["uarm" + s], (0, 0, -.6)), G3J["farm" + s], np.add(np.multiply(G3J["hand" + s], .8), np.multiply(G3J["farm" + s], .2))], 1.35))
