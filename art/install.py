#!/usr/bin/python3
"""install.py <model> [mapping key=json value ...]: put a fitted kit model into the pack.

Fetches out/<model>.glb and .share.npy from the build machine (KITHOST, not set = this one), stores the GLB as
out/glb/kit_<model>.glb, points pack/mapping.json at it ("source"), builds the .tyrm and the Army Painter shares (.paint),
and prints how far each repaint moves the colours. Clip names come from art/kits.py.
"""
import fcntl, io, json, os, struct, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
TOOLS = os.environ.get("TOOLS", os.path.expanduser("~/workspace/dow4-factions-votann/tools")); sys.path[:0] = [TOOLS, HERE]
import pack_paint, kits  # noqa: E402
LUM = np.array([.2126, .7152, .0722], np.float32); HOST = os.environ.get("KITHOST", "")

def base(glb):
    b = open(glb, "rb").read(); L = struct.unpack("<I", b[12:16])[0]; d = json.loads(b[20:20 + L]); o = 28 + L
    t = d["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["index"]; v = d["bufferViews"][d["images"][d["textures"][t]["source"]]["bufferView"]]
    s = o + v.get("byteOffset", 0); return np.asarray(Image.open(io.BytesIO(b[s:s + v["byteLength"]])).convert("RGB"), np.float32) / 255, [a["name"] for a in d.get("animations", [])]

def main():
    name = sys.argv[1]; K = kits.KITS.get(name) or kits.OTHER[name]; file = K.get("of", name); G = f"{REPO}/out/glb/kit_{file}.glb"; tmp = f"{REPO}/out/share_{name}.npy"
    src = f"{HOST}:.cache/votann/out/" if HOST else os.path.expanduser(os.environ.get("KITS", "~/.cache/votann")) + "/out/"
    subprocess.run(["rsync", "-a", f"{src}{file}.glb", G], check=True); subprocess.run(["rsync", "-a", f"{src}{file}.share.npy", tmp], check=True)
    F, clips = base(G); mp = f"{REPO}/pack/mapping.json"; M = json.load(open(mp)); e = M["models"].setdefault(name, {}); e["source"] = "kit_" + file; e.pop("_standin", None)
    e.update(K.get("map", {})); e.update(kits.MOVE.get(name, {})); e.update({k: json.loads(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])})
    e = {k: v for k, v in e.items() if v is not None}; M["models"][name] = e
    miss = [c for k in ("idle", "move", "melee", "fire", "die") for c in e.get(k, []) if c not in clips]
    if miss: sys.exit(f"{name}: clips not in the model: {miss}; it has {clips}")
    json.dump(M, open(mp, "w"), indent=1, ensure_ascii=False); open(mp, "a").write("\n")
    r = subprocess.run(["/usr/bin/python3", f"{TOOLS}/pack_models.py", REPO, name, "--force"], check=True, capture_output=True, text=True).stdout; print(r.strip().splitlines()[0])
    if "size" in K:                      # metres in the game: the kit's own rest height times "size" (plume and spear included)
        M["models"][name]["height"] = round(float(r.split("height ")[1].split()[0]) * K["size"], 2); json.dump(M, open(mp, "w"), indent=1, ensure_ascii=False); open(mp, "a").write("\n"); print("height", M["models"][name]["height"])
    sch = json.loads("\n".join(l for l in open(f"{REPO}/pack/schemes.json").read().splitlines() if not l.strip().startswith("//"))); sch = sch["schemes"] if isinstance(sch, dict) else sch
    C = lambda s: np.array([s[k] for k in ("primary", "secondary", "trim")], np.float32) / 255
    first = C(sch[0]); W = np.load(tmp).astype(np.float32) / 255
    if W.shape[0] != F.shape[0]: k = F.shape[0] // W.shape[0]; W = W.repeat(k, 0).repeat(k, 1)
    lum = F @ LUM; k = np.stack([np.minimum(lum / (first[i] @ LUM), (F / np.maximum(first[i], .04)).min(-1)) for i in range(3)], -1); S = np.clip(k, 0, 1) * W
    pack_paint.write(f"{REPO}/out/models/{name}.paint", S)
    os.makedirs(f"{REPO}/out/check", exist_ok=True); ims = [F] + [np.clip(F + S @ (C(s) - first), 0, 1) for s in sch[1:4]]
    Image.fromarray((np.concatenate([i[::4, ::4] for i in ims], 1) * 255).astype(np.uint8)).save(f"{REPO}/out/check/paint_{name}.png"); os.remove(tmp)
    print(name, "installed;", len(clips), "clips; share means", S.reshape(-1, 3).mean(0).round(2).tolist())

if __name__ == "__main__":
    lock = open(f"{REPO}/out/.install.lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX); main()      # several people install at once: one after the other
