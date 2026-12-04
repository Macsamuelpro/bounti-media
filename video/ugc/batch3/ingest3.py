"""Batch 2026-12-04: unzip each UGC zip into its own folder (untrusted data), then build ugc/<ID>/src/c#.mp4 + wav/c#.wav
sorted by the number after the underscore. UGC23/UGC24 split per TO-EDIT.md; kitchen zip -> UGCK (all 12)."""
import os, sys, glob, zipfile, subprocess, shutil
S = os.path.dirname(os.path.abspath(__file__)); Z = sys.argv[1]; IN = os.path.join(S, "ugc_in")
ZIPS = {"UGC16": "UGC16_Myth-Busting_Jay.zip", "UGC17": "UGC17_GRWM_Maya.zip", "UGC18": "UGC18_Mini-Documentary_Toby.zip", "UGC19": "UGC19_Before-vs-After_Leo.zip",
        "UGC20": "UGC20_Unfiltered-Review_Tasha.zip", "UGC21": "UGC21_Opportunity-Breakdown_Hailey.zip", "UGC22": "UGC22_Social-Media-Economy_Jay.zip",
        "UGC2324": "UGC23+UGC24_Withdraw-and-Cash-Out_Daniel.zip", "UGC25B": "UGC25B_Youre-Broke_American.zip", "UGCK": "UGC-UNIDENTIFIED_Kitchen-Woman_12-clips.zip"}
def key(f): return int(os.path.basename(f).rsplit("_", 1)[1].split(".")[0])
def build(pid, clips):
    P = os.path.join(S, "ugc", pid); shutil.rmtree(os.path.join(P, "src"), ignore_errors=True); shutil.rmtree(os.path.join(P, "wav"), ignore_errors=True)
    os.makedirs(os.path.join(P, "src")); os.makedirs(os.path.join(P, "wav"))
    for i, f in enumerate(clips, 1):
        os.symlink(f, os.path.join(P, "src", f"c{i}.mp4"))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", os.path.join(P, "wav", f"c{i}.wav")], stdin=subprocess.DEVNULL)
    print(pid, len(clips), [os.path.basename(c).rsplit("_", 1)[0] for c in clips])
for pid, z in ZIPS.items():
    d = os.path.join(IN, pid); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    with zipfile.ZipFile(os.path.join(Z, z)) as zf:
        for m in zf.infolist():
            if m.is_dir() or not m.filename.lower().endswith(".mp4") or ".." in m.filename: continue
            out = os.path.join(d, os.path.basename(m.filename))
            with zf.open(m) as src, open(out, "wb") as dst: shutil.copyfileobj(src, dst)
    clips = sorted(glob.glob(os.path.join(d, "*.mp4")), key=key)
    if pid == "UGC2324": build("UGC23", clips[:5]); build("UGC24", clips[5:])
    else: build(pid, clips)
