#!/usr/bin/python3
"""Put the finished buildings (art/buildings, built with tools/remake/build.sh of dow4-factions) into the pack.

    flock out/.install.lock art/install_buildings.py [model ...]

Several people write pack/mapping.json: always run it under that lock. For every building with a final build and no failed gate:
its mapping entry, out/remake/accepted.txt, out/models/<model>.tyrm (tools/pack_models.py) and the Army Painter shares
(.paint; pack/paint.json names the materials). The shares are made with the functions of tools/pack_paint.py and not by that
script itself, because it rewrites pack/schemes.json from team colour files, which this pack does not have.
OLD=<folder with earlier .tyrm files>: also prints box and ground level against those."""
import gzip, json, os, shutil, struct, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
TOOLS = os.environ.get("TOOLS", os.path.expanduser("~/workspace/dow4-factions/tools")); sys.path.insert(0, TOOLS)
import pack_models, pack_paint  # noqa: E402

GUN = {"yaw": "bone_aim_horiz", "pitch": ["bone_aim_vert"]}


def stages(**k):
    return {"stages": {"build": "build", **k}}


DOOR = dict(make="make", work="work", study="study", pace=[4, 0.4])
STILL = stages(study="study", pace=[1, 1])
B = {"bld_hq": {"height": 23.8, **stages(door="door", **DOOR)}, "bld_barracks": {"height": 6.85, **stages(door="door", **DOOR)},
     "bld_machine_shrine": {"height": 23.32, **stages(door="door", lift=1.1, **DOOR)}, "bld_hall": {"height": 14.0, **stages(door="door", **DOOR)},
     "bld_librarium": {"height": 20.5, **stages(study="study", pace=[1, 3])}, "bld_teleporter": {"height": 16.4, **stages(work="work", study="study", pace=[4, 2])},
     "bld_listening_post": {"height": 6.5, **STILL}, "bld_listening_post_2": {"height": 8.5, **STILL}, "bld_listening_post_3": {"height": 10.5, **STILL},
     "bld_generator": {"height": 8.35, **stages(study="study", pace=[3, 0.4])}, "bld_powernode": {"height": 11.55, **STILL},
     "bld_turret": {"height": 2.9, "idle": ["idle_1"], "aim": [dict(GUN, front=180)], **STILL},      # its gun is modelled looking backwards
     "bld_bunker": {"height": 10.3, "aim": [GUN], **STILL}}
KEYS = {"bdg_vot_listeningpost_s2*": "bld_listening_post_2", "bdg_vot_listeningpost_s3*": "bld_listening_post_3"}


def save(path, data):
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False); f.write("\n")
    os.replace(path + ".tmp", path)


def bounds(path):
    """Box of a .tyrm in the game's axes (rest pose), and its written height."""
    b, o = gzip.open(path).read(), 8
    def u(f):
        nonlocal o
        v = struct.unpack_from("<" + f, b, o); o += struct.calcsize("<" + f); return v
    def st():
        nonlocal o
        n, = u("H"); o += n
    n, = u("I")
    for _ in range(n): st(); u("i10f")
    k = n; n, = u("I")
    for _ in range(n): st(); s, = u("I"); o += s
    n, = u("I"); P = np.frombuffer(b, "<f4", 3 * n, o).reshape(-1, 3); o += (12 + 12 + 8 + 8 + 16) * n + 64 * k
    n, = u("I")
    for _ in range(n): _, c = u("iI"); o += 4 * c
    q = u("6f"); return P.min(0), P.max(0), q[4] - q[1]


def main():
    names = [m for m in B if not sys.argv[1:] or m in sys.argv[1:]]
    ok = [m for m in names if pack_models.remade(REPO, m)[0]]
    for m in names:
        if m not in ok: print(m, "left out:", pack_models.remade(REPO, m)[1])
    mp = f"{REPO}/pack/mapping.json"; M = json.load(open(mp, encoding="utf-8"))
    for m in ok:
        e = {"source": m, "idle": ["idle"], **B[m]}
        if M["models"].get(m) != e:
            M["models"][m] = e
    U, units = {}, list(M["units"])
    for k, v in M["units"].items():
        if k in KEYS: continue
        U[k] = v
        if k == "bdg_vot_listeningpost*": U.update({a: b for a, b in KEYS.items() if b in M["models"]})
    M["units"] = U
    if list(U) != units or M != json.load(open(mp, encoding="utf-8")):      # (else the file keeps its layout)
        save(mp, M)
    acc = pack_models.accepted(REPO) | set(ok)
    with open(f"{REPO}/out/remake/accepted.txt", "w") as f:
        f.write("# own buildings; tools/pack_models.py builds these from out/remake/<name>/<name>.glb\n" + "\n".join(m for m in B if m in acc) + "\n")
    subprocess.run(["/usr/bin/python3", f"{TOOLS}/pack_models.py", REPO, *ok, "--force"], check=True)
    cfg = pack_models.load_jsonc(f"{REPO}/pack/paint.json"); sch = pack_models.load_jsonc(f"{REPO}/pack/schemes.json")
    first = np.array([sch[0][k] for k in ("primary", "secondary", "trim")], np.float32) / 255
    os.makedirs(f"{REPO}/out/paint", exist_ok=True)
    for m in ok:
        tmp = f"{REPO}/out/paint/work/{m}"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
        F, S, glow = pack_paint.building(REPO, m, pack_models.remade(REPO, m)[0], cfg, tmp, first)
        if glow is not None: S = S * np.clip(1 - glow.max(-1) * 4, 0, 1)[..., None]          # what shines keeps its colour
        pack_paint.write(f"{REPO}/out/models/{m}.paint", S); pack_paint.sheet(f"{REPO}/out/paint/{m}.jpg", F, S, sch)
        print(m, "painted", [f"{(S[..., i] > .1).mean():.0%}" for i in range(3)], flush=True); shutil.rmtree(tmp)
    old = os.environ.get("OLD")
    for m in ok if old else []:
        a, b, h = bounds(f"{REPO}/out/models/{m}.tyrm"); k = B[m]["height"] / h
        like = f"{old}/{m if os.path.exists(f'{old}/{m}.tyrm') else 'bld_listening_post'}.tyrm"
        c, d, g = bounds(like); q = {"bld_listening_post_2": 6.5, "bld_listening_post_3": 6.5}.get(m, B[m]["height"]) / g
        print(f"{m:21} in the game {(b - a)[0] * k:5.1f} x {(b - a)[2] * k:5.1f} x {(b - a)[1] * k:5.1f} m, foot at {a[1] * k:5.2f}; stand-in "
              f"{(d - c)[0] * q:5.1f} x {(d - c)[2] * q:5.1f} x {(d - c)[1] * q:5.1f}, foot at {c[1] * q:5.2f}")


if __name__ == "__main__":
    main()
