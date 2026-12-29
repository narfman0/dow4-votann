#!/usr/bin/env python3
"""The voices of this pack: our own texts (lines.json) spoken by generated voices (cast.py). Only what is missing or changed is made.

    speak.py cast   [who ...]   reference clips, TAKES of each (default 3)
    speak.py choose [who ...]   listen to them and choose
    speak.py lines  [who ...]   speak every line that has no good take yet, with seed SEED
    speak.py check  [who ...]   finish every take (trim, level, filter) and let a speech recogniser listen, a second one where the first heard other words
    speak.py index              best take of each line -> out/audio/speech/<set>/<event>/*.ogg and out/audio/index.json
    speak.py report             counts, seconds, doubtful lines, pitch table
    speak.py plan               what `lines` would speak

Everything again: cast, choose, lines, check, then SEED=2 lines, check, SEED=3 ... until `plan` is empty, index, report.
Python: a venv with qwen-tts, torch, soundfile (cast, lines); numpy, soundfile and ffmpeg are enough for the rest.
Model: Qwen3-TTS 1.7B (Apache 2.0). VoiceDesign makes the reference clip, Base speaks with it. About 11 GB of memory.
Env: VOICE_WORK   working folder (default ~/.cache/votann/voices)
     SPEECH_API   address of a Whisper server that speaks the OpenAI protocol, "http://host:port" (check)
     THREADS, DTYPE (float32, bfloat16), WORDS (words per batch, 64 fit into 11 GB), SEED, TAKES
Takes are not repeatable to the bit: a line's sound depends on the batch it was spoken in."""
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cast import CAST, mood  # noqa: E402

WORK = Path(os.environ.get("VOICE_WORK", os.path.expanduser("~/.cache/votann/voices")))
AUDIO = HERE.parent / "out" / "audio"
LINES = json.loads((HERE / "lines.json").read_text())
REFS, RAW, MADE = WORK / "refs", WORK / "raw", WORK / "made"
for d in (REFS, RAW, MADE):
    d.mkdir(parents=True, exist_ok=True)
MODELS = ("Systran/faster-whisper-small", "Systran/faster-distil-whisper-small.en")
LONGEST = 4.5   # seconds
LEVEL = -20.0   # LUFS
FILTER = {"vehicle": "highpass=f=320:p=2,lowpass=f=3500:p=2,acompressor=threshold=0.08:ratio=4:attack=4:release=80:makeup=2,asoftclip=type=tanh:threshold=0.9",
          "ironkin": "aecho=0.9:0.9:7|13:0.32|0.2,equalizer=f=2600:t=q:w=1.2:g=3,highpass=f=90"}


def short(*what):
    return hashlib.sha1("|".join(map(str, what)).encode()).hexdigest()[:10]


# ---- reference clips

def ref_text(who, m):
    how, text = CAST[who]["moods"][m]
    return f"{CAST[who]['voice']} {how}", text


def ref_takes(who, m):
    who = CAST[who].get("as", who)      # a set that borrows another one's voice
    return sorted(REFS.glob(f"{who}_{m}_{short(*ref_text(who, m))}.[0-9]*.wav"))


def ref_choice():
    f = WORK / "refs.json"
    return json.loads(f.read_text()) if f.exists() else {}


def ref_file(who, m):
    """the chosen take of a reference clip (refs.json, written by `cast`)"""
    name = ref_choice().get(f"{CAST[who].get('as', who)}_{m}")
    takes = ref_takes(who, m)
    return next((t for t in takes if t.name == name), takes[0] if takes else None)


# ---- lines

def all_lines(only=()):
    for who, events in LINES.items():
        if only and who not in only:
            continue
        for event, texts in events.items():
            for n, text in enumerate(texts):
                m = mood(who, event)
                ref = ref_file(who, m)
                yield {"who": who, "event": event, "n": n, "text": text, "mood": m, "ref": ref,
                       "key": short(who, m, ref.name if ref else "-", text)}


def takes(line):
    return sorted(RAW.glob(f"{line['key']}.*.wav"), key=lambda p: int(p.name.split(".")[1]))


def made_file(line, take):
    return MADE / f"{take.stem}.{short(FILTER.get(line['who'], ''), LEVEL, 3)}.ogg"


def load_checks():
    f = WORK / "checks.json"
    checks = json.loads(f.read_text()) if f.exists() else {}
    for c in checks.values():  # judged again each time: SAME may know more words now
        both = c["heard"], c["other"]
        c["wrong"], c["heard"] = min((round(wrong(words(c["text"]), words(h)), 3), h) for h in both if h) if any(both) else (1, "")
        c["other"] = both[both[0] == c["heard"]]
        c["faults"] = ["words"] * (c["wrong"] > 0) + [x for x in c["faults"] if x != "words"]
    return checks


def best(line, checks):
    """(take, its check) with the fewest faults; None when nothing has been checked"""
    got = [(checks[made_file(line, t).name], t) for t in takes(line) if made_file(line, t).name in checks]
    return min(got, key=lambda g: (len(g[0]["faults"]), g[0]["wrong"]))[::-1] if got else None


def missing(only=()):
    checks, out = load_checks(), []
    for x in all_lines(only):
        b = best(x, checks)
        if (not b or b[1]["faults"]) and not any(made_file(x, t).name not in checks for t in takes(x)):
            out.append(x)
    return out


# ---- sound

def pitch(x, r):
    """pitch of the voiced 60 ms windows: autocorrelation divided by the window's own (Boersma), the shortest lag near the best"""
    n, h, out = int(.06 * r), int(.015 * r), []
    lim, w = np.sqrt((x ** 2).mean()) * .5, np.hanning(n)
    corr = lambda s: np.fft.irfft(np.abs(np.fft.rfft(s, 4 * n)) ** 2)[:n]
    own, lo, hi = corr(w), int(r / 500), int(r / 50)
    for i in range(0, len(x) - n, h):
        s = x[i:i + n]
        if np.sqrt((s ** 2).mean()) < lim:
            continue
        a = corr((s - s.mean()) * w) / own * own[0]
        a = a[:hi + 1] / a[0]
        k = np.flatnonzero((a[lo:hi] > a[lo - 1:hi - 1]) & (a[lo:hi] >= a[lo + 1:hi + 1])) + lo
        if len(k) and a[k].max() > .5:
            out.append(r / k[a[k] > a[k].max() * .93][0])
    return np.array(out or [0.0])


def envelope(x, r):
    n = int(.01 * r)
    return np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)), n


def trim(x, r):
    """cut the silence at both ends (40 ms before, 90 ms after are kept); (sound, does it end in the middle of a sound)"""
    e, n = envelope(x, r)
    loud = np.flatnonzero(e > e.max() * .02)
    a, b = max(0, loud[0] * n - int(.04 * r)), min(len(x), (loud[-1] + 1) * n + int(.09 * r))
    cut = e[-3:].max() > e.max() * .15
    x = x[a:b].copy()
    i, o = int(.008 * r), int(.04 * r)
    x[:i] *= np.linspace(0, 1, i)
    x[-o:] *= np.linspace(1, 0, o)
    return x, bool(cut)


def lufs(f):
    t = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(f), "-af", "apad=pad_dur=0.5,ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    t = t[t.rfind("Summary:"):]
    return float(re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", t).group(1)), float(re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", t).group(1))


def finish(line, take):
    """raw take -> trimmed, filtered, levelled ogg: mono, 24000 Hz, Vorbis"""
    out = made_file(line, take)
    if out.exists():
        return out
    x, r = sf.read(take)
    x, _ = trim(x, r)
    a, b = out.with_suffix(".a.wav"), out.with_suffix(".b.wav")
    sf.write(a, x, r, subtype="FLOAT")
    run = lambda i, af, o, *more: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(i), "-af", af, "-ac", "1", "-ar", "24000", *more, str(o)], check=True)
    run(a, FILTER.get(line["who"], "anull"), b, "-c:a", "pcm_f32le")
    gain = LEVEL - lufs(b)[0]
    tmp = out.with_suffix(".tmp.ogg")
    run(b, f"volume={gain:.2f}dB,alimiter=limit=0.89:level=false:attack=2:release=40", tmp, "-c:a", "libvorbis", "-q:a", "4", "-map_metadata", "-1")
    tmp.rename(out)
    a.unlink(), b.unlink()
    return out


# ---- listening

def hear(f, model):
    for _ in range(3):
        t = subprocess.run(["curl", "-s", "-m", "90", os.environ["SPEECH_API"].rstrip("/") + "/v1/audio/transcriptions", "-F", "model=" + model, "-F", "language=en", "-F", f"file=@{f}"], capture_output=True, text=True).stdout
        try:
            return json.loads(t)["text"].strip()
        except (ValueError, KeyError):
            time.sleep(2)
    raise SystemExit(f"no answer from the speech recogniser: {t[:200]}")


# words that sound alike, spellings, and invented names in the ways a recogniser writes them
SAME = [r"\b(or|oar)\b=ore", r"\b(seem|seems)\b=seam", r"\bsites\b=sights", r"\bwhole\b=hole", r"\baxis\b=axes", r"\bhours\b=ours", r"\b(hearthkin|hearth kin|hearthkyn|heart kin|harthkin|harthken|heartkin|half kin|hearthkins|heath kin)\b=hearthkyn",
        r"\b(kindreds|kindred s)\b=kindred", r"\barmou?r s\b=armours", r"\barmor(s?)\b=armour\1", r"\bcolou?r\b=colour", r"\bhonor\b=honour", r"\bfavorite\b=favourite", r"\bforever\b=for ever",
        r"\bshortcut\b=short cut", r"\b(taillight|tail lights|tale light)\b=tail light", r"\b400\b=four hundred", r"\b1000\b=a thousand", r"\b30\b=thirty", r"\b(9|nine) tons?\b=nine tons",
        r"\b2nd\b=second", r"\b2\b=two", r"\b1\b=one", r"\b(okay|ok)\b=", r"\b(i|eye|aye)\b=i", r"\bya\b=you", r"\b(whos)\b=whos", r"\b(coyle|coil)s?\b=coil", r"\bcoiled\b=coil", r"\bhey\b=", r"\b(ha|hah|ah|oh|bah|ow|o)\b=",
        r"\bmeter\b=metre", r"\bpaint work\b=paintwork", r"\bgrey\b=gray", r"\bits\b=it is", r"\bthats\b=that is", r"\btheyre\b=they are", r"\bwere\b=we are", r"\bim\b=i am", r"\btheres\b=there is",
        r"\byoure\b=you are", r"\bill\b=i will", r"\bthatll\b=that will", r"\bdont\b=do not", r"\bcannot\b=can not", r"\bcant\b=can not", r"\bive\b=i have", r"\bweve\b=we have", r"\btheyve\b=they have",
        r"\bwont\b=will not", r"\bisnt\b=is not", r"\bshes\b=she is", r"\bwell\b=we will", r"\byoull\b=you will", r"\b(\w+)s\b=\1"]
SAME = [(re.compile(a), b) for a, b in (s.rsplit("=", 1) for s in SAME)]


def words(s):
    s = re.sub(r"[^a-z0-9 ]", " ", s.lower().replace("'", "").replace("\u2019", "").replace(",000", "000"))
    for a, b in SAME:
        s = a.sub(b, s)
    return s.split()


def wrong(a, b):
    """share of wrong words; letters that only fall into words in another way do not count"""
    if "".join(a) == "".join(b):
        return 0.0
    m = difflib.SequenceMatcher(None, a, b, False)
    return 1 - sum(x.size for x in m.get_matching_blocks()) * 2 / max(1, len(a) + len(b))


def listen(line, take):
    f = finish(line, take)
    x, r = sf.read(take)
    _, cut = trim(x, r)
    y, q = sf.read(f)
    said, w = [], []
    for m in MODELS:  # the second one is asked only about what the first did not understand
        said.append(hear(f, m))
        w.append(wrong(words(line["text"]), words(said[-1])))
        if w[-1] == 0:
            break
    i = w.index(min(w))
    sec, n = len(y) / q, len(line["text"].split())
    level, peak = lufs(f)
    faults = []
    if w[i] > 0:
        faults.append("words")
    if sec > LONGEST:
        faults.append("long")
    if cut:
        faults.append("cut off")
    if n / sec > 5.5:
        faults.append("rushed")
    if sec > 1.2 + n * .62:
        faults.append("slow")
    e, _ = envelope(y, q)
    quiet = e < e.max() * .02
    gap = max((len(g) for g in "".join("q" if v else "x" for v in quiet).split("x")), default=0) / 100
    if gap > 1.0:
        faults.append("hole")
    return {"text": line["text"], "heard": said[i], "other": said[1 - i] if len(said) > 1 else "", "wrong": round(w[i], 3), "sec": round(sec, 2), "f0": round(float(np.median(pitch(trim(x, r)[0], r)))), "lufs": level, "peak": peak, "faults": faults}


# ---- commands

def model(kind):
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(int(os.environ.get("THREADS", "11")))
    return torch, Qwen3TTSModel.from_pretrained(f"Qwen/Qwen3-TTS-12Hz-1.7B-{kind}", device_map="cpu", dtype=getattr(torch, os.environ.get("DTYPE", "float32")), attn_implementation="sdpa")


def cmd_cast(only):
    want = [(w, m, t) for w in CAST if not only or w in only for m in CAST[w]["moods"] for t in range(int(os.environ.get("TAKES", "3")))]
    want = [(w, m, t, REFS / f"{w}_{m}_{short(*ref_text(w, m))}.{t}.wav") for w, m, t in want]
    want = [x for x in want if not x[3].exists()]
    print(len(want), "reference clips to make", flush=True)
    if want:
        torch, m = model("VoiceDesign")
        size = int(os.environ.get("CLIPS", "3"))
        for i in range(0, len(want), size):
            part = want[i:i + size]
            torch.manual_seed(100 + part[0][2] + i)
            t0 = time.time()
            got, r = m.generate_voice_design(text=[ref_text(w, md)[1] for w, md, _, _ in part], instruct=[ref_text(w, md)[0] for w, md, _, _ in part], language=["English"] * len(part))
            for (w, md, t, f), x in zip(part, got):
                sf.write(f, x, r)
                print(f.name, f"{len(x) / r:.1f} s, pitch {np.median(pitch(x, r)):.0f}", flush=True)
            print(f"-- {time.time() - t0:.0f} s", flush=True)


def cmd_choose(only):
    """refs.json: the calm take whose pitch is nearest to "f0"; of the other moods the take nearest to 1.5 times that (shout) or
    1.1 times (hurt). A clip that a recogniser does not understand is out. Lines written into refs.json by hand stay."""
    choice, f = ref_choice(), WORK / "refs_heard.json"
    heard = json.loads(f.read_text()) if f.exists() else {}
    for who in CAST:
        if only and who not in only:
            continue
        for m in CAST[who]["moods"]:
            aim, text = CAST[who]["f0"] * {"calm": 1, "shout": 1.5, "hurt": 1.1}[m], words(ref_text(who, m)[1])
            hz = {t: float(np.median(pitch(*sf.read(t)))) for t in ref_takes(who, m)}
            order = sorted(hz, key=lambda t: abs(np.log2(hz[t] / aim)))
            name = f"{who}_{m}"
            if choice.get(name) not in [t.name for t in order]:
                for t in order:  # the nearest one that is understood
                    for md in MODELS:
                        if f"{t.name} {md}" not in heard:
                            heard[f"{t.name} {md}"] = hear(t, md)
                        if wrong(text, words(heard[f"{t.name} {md}"])) <= .1:
                            break
                    else:
                        continue
                    choice[name] = t.name
                    break
            print(f"{name}: wanted {aim:.0f} Hz, takes", *(f"{'*' if t.name == choice.get(name) else ''}{hz[t]:.0f}" for t in hz), flush=True)
    f.write_text(json.dumps(heard, indent=0))
    (WORK / "refs.json").write_text(json.dumps(choice, indent=1, sort_keys=True))


def cmd_lines(only):
    seed = int(os.environ.get("SEED", "1"))
    todo = [x for x in missing(only) if not (RAW / f"{x['key']}.{seed}.wav").exists()]
    print(len(todo), "lines to speak with seed", seed, flush=True)
    if not todo:
        return
    torch, m = model("Base")
    # one model pass serves a whole batch: lines of about one length together, no more words at once than memory holds
    size, parts = int(os.environ.get("WORDS", "64")), []
    for x in sorted(todo, key=lambda x: (len(x["text"]), x["key"])):
        if not parts or (len(parts[-1]) + 1) * len(x["text"].split()) > size:
            parts.append([])
        parts[-1].append(x)
    prompts, t0, total = {}, time.time(), 0
    for i, part in enumerate(parts):
        for x in part:
            if x["ref"] not in prompts:
                prompts[x["ref"]] = m.create_voice_clone_prompt(ref_audio=str(x["ref"]), ref_text=CAST[x["who"]]["moods"][x["mood"]][1])[0]
        torch.manual_seed(seed * 1000 + i)
        t = time.time()
        got, r = m.generate_voice_clone(text=[x["text"] for x in part], language=["English"] * len(part), voice_clone_prompt=[prompts[x["ref"]] for x in part],
                                        max_new_tokens=int(12.5 * (2.5 + max(len(x["text"].split()) for x in part) / 1.6)))
        for x, w in zip(part, got):
            f = RAW / f"{x['key']}.{seed}.wav"
            sf.write(f.with_suffix(".part"), w, r, format="WAV")
            f.with_suffix(".part").rename(f)
        sec = sum(len(w) for w in got) / r
        total += sec
        print(f"{i + 1}/{len(parts)}: {len(part)} lines, {sec:.0f} s of speech in {time.time() - t:.0f} s; all {total:.0f} s in {time.time() - t0:.0f} s", flush=True)


def cmd_check(only):
    checks = load_checks()
    todo = [(x, t) for x in all_lines(only) for t in takes(x) if made_file(x, t).name not in checks]
    print(len(todo), "takes to listen to", flush=True)
    with ThreadPoolExecutor(4) as ex:
        for i, ((x, t), c) in enumerate(zip(todo, ex.map(lambda a: listen(*a), todo))):
            checks[made_file(x, t).name] = c
            if i % 40 == 39 or i == len(todo) - 1:
                (WORK / "checks.json").write_text(json.dumps(checks, indent=0))
    every = [(x, checks[made_file(x, t).name]) for x in all_lines() for t in takes(x) if made_file(x, t).name in checks]
    for key in {(x["who"], x["mood"]) for x, _ in every}:  # a take that has slipped into another voice
        mine = [c for x, c in every if (x["who"], x["mood"]) == key]
        usual = np.median([c["f0"] for c in mine if c["f0"]] or [0])
        for c in mine:
            off = c["f0"] and abs(np.log2(c["f0"] / usual)) > .75
            c["faults"] = [f for f in c["faults"] if f != "pitch"] + ["pitch"] * bool(off)
    (WORK / "checks.json").write_text(json.dumps(checks, indent=0))
    state = [(x, best(x, checks)) for x in all_lines(only)]
    bad = [(x, b) for x, b in state if not b or b[1]["faults"]]
    for x, b in bad:
        print(f"{x['who']}/{x['event']}/{x['n']}  {x['text']}  ->  " + (f"{b[1]['heard']} | {b[1]['other']}  {b[1]['sec']} s {' '.join(b[1]['faults'])}, {len(takes(x))} takes" if b else "not spoken"))
    print(f"{len(state) - len(bad)} of {len(state)} lines good, {len(bad)} not")


def cmd_plan(only):
    for x in missing(only):
        print(x["who"], x["event"], x["text"])


def cmd_index(only):
    checks, index, keep = load_checks(), {}, set()
    for x in all_lines():
        b = best(x, checks)
        if not b:
            print("no take:", x["who"], x["event"], x["text"])
            continue
        rel = f"speech/{x['who']}/{x['event']}/{x['n'] + 1:02d}_{x['key'][:6]}.ogg"
        f, src = AUDIO / rel, made_file(x, b[0])
        f.parent.mkdir(parents=True, exist_ok=True)
        if not f.exists() or f.read_bytes() != src.read_bytes():
            shutil.copyfile(src, f)
        keep.add(f)
        index.setdefault(x["who"], {}).setdefault(x["event"], []).append(rel)
    for f in (AUDIO / "speech").rglob("*.ogg"):
        if f not in keep:
            f.unlink()
    (AUDIO / "index.json").write_text(json.dumps({"speech": index}, indent=1, sort_keys=True))
    print(len(keep), "files in", len(index), "sets")


def cmd_report(only):
    checks, index = load_checks(), json.loads((AUDIO / "index.json").read_text())["speech"]
    bad = 0
    for files in (l for ev in index.values() for l in ev.values()):
        for rel in files:
            p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,sample_rate,channels", "-of", "csv=p=0", str(AUDIO / rel)], capture_output=True, text=True)
            d = subprocess.run(["ffmpeg", "-v", "error", "-i", str(AUDIO / rel), "-f", "null", "-"], capture_output=True, text=True)
            if p.stdout.strip() != "vorbis,24000,1" or p.returncode or d.returncode or d.stderr:
                bad += 1
                print("bad file:", rel, p.stdout, p.stderr, d.stderr)
    print("set                lines  seconds  longest   pitch: all  calm shout  hurt   LUFS (lowest..highest)")
    n = sec = 0
    doubt = []
    for who in LINES:
        rows = [(x, best(x, checks)[1]) for x in all_lines([who]) if best(x, checks)]
        f0 = {m: [c["f0"] for x, c in rows if m in ("all", x["mood"]) and c["f0"]] for m in ("all", "calm", "shout", "hurt")}
        med = {m: np.median(v) if v else 0 for m, v in f0.items()}
        s = [c["sec"] for _, c in rows]
        n, sec = n + len(rows), sec + sum(s)
        print(f"{who:18s} {sum(map(len, index[who].values())):5d} {sum(s):8.1f} {max(s):8.2f} {med['all']:12.0f} {med['calm']:5.0f} {med['shout']:5.0f} {med['hurt']:5.0f}   {min(c['lufs'] for _, c in rows)}..{max(c['lufs'] for _, c in rows)}")
        for x, c in rows:
            if c["faults"]:
                doubt.append(f"  {who}/{x['event']}: {x['text']}  heard: {c['heard']}  ({', '.join(c['faults'])}; pitch {c['f0']}, others {med[x['mood']]:.0f})")
    print(f"{n} lines, {sec:.0f} s, {bad} bad files, {len(doubt)} doubtful:")
    print("\n".join(doubt))


if __name__ == "__main__":
    known = {k[4:]: v for k, v in globals().items() if k.startswith("cmd_")}
    if len(sys.argv) < 2 or sys.argv[1] not in known:
        sys.exit(__doc__)
    known[sys.argv[1]](sys.argv[2:])
