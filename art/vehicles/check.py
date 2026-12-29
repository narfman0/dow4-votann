"""check.py <model.glb>...: reads the finished file itself: meshes, materials, picture sizes, bones, clips (length, step at the seam), box, share picture. python3 + numpy"""
import json, struct, sys, os, numpy as np
CT = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
for f in sys.argv[1:]:
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); d = np.dtype(CT[a["componentType"]]); k = NC[a["type"]]; assert v.get("byteStride", d.itemsize * k) == d.itemsize * k; return np.frombuffer(B, d, a["count"] * k, o).reshape(-1, k)
    P = [p for m in J["meshes"] for p in m["primitives"]]; X = np.concatenate([acc(p["attributes"]["POSITION"]) for p in P]); W = np.concatenate([acc(p["attributes"]["WEIGHTS_0"]).astype(float) for p in P]); W = W / W.sum(1, keepdims=True); I = np.concatenate([acc(p["attributes"]["JOINTS_0"]) for p in P]); jn = [J["nodes"][k]["name"] for k in J["skins"][0]["joints"]]; use = np.bincount(I.ravel(), (W > .01).ravel(), len(jn)).astype(int)
    print("==", os.path.basename(f), len(b) // 1024, "KB | meshes", len(J["meshes"]), "primitives", len(P), "materials", len(J["materials"]), "skins", len(J["skins"]), "| triangles", sum(J["accessors"][p["indices"]]["count"] for p in P) // 3, "vertices", len(X), "| box (y up)", X.min(0).round(2).tolist(), X.max(0).round(2).tolist())
    print("   bones", {a: int(c) for a, c in zip(jn, use)}, "| textures", sorted(k for k in list(J["materials"][0]["pbrMetallicRoughness"]) + list(J["materials"][0]) if "exture" in k))
    for m in J["images"]: v = J["bufferViews"][m["bufferView"]]; q = B[v.get("byteOffset", 0):][:32]; print("   picture", m["name"], struct.unpack(">II", q[16:24]) if q[1:4] == b"PNG" else m["mimeType"])
    for a in J["animations"]:
        T = 0; gap = 0; bad = 0; step = 0
        for c in a["channels"]:
            s = a["samplers"][c["sampler"]]; t, v = acc(s["input"])[:, 0], acc(s["output"]); T = max(T, float(t[-1])); bad += int(~np.isfinite(v).all()) + int(c["target"]["node"] not in J["skins"][0]["joints"])
            if c["target"]["path"] != "scale" and len(v) > 2: d = np.abs(v[-1] - v[0]).max(); gap = max(gap, float(d)); step = max(step, float(np.abs(np.diff(v, axis=0)).max()))
        print("   clip %-8s %.2f s  first-to-last %.4f  largest step %.3f  bad %d" % (a["name"], T, gap, step, bad))
    s = f.replace(".glb", ".share.npy")
    if os.path.exists(s): a = np.load(s); print("   share", a.shape, a.dtype, "part of the picture per colour", [(round(float((a[..., i] > 128).mean()), 2)) for i in range(3)])
