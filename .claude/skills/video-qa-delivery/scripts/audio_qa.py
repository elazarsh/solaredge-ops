#!/usr/bin/env python3
"""בדיקת שמע במעבר ffmpeg אחד: עוצמה, שיא, שתיקות ופערים. בלי מודל, בלי רשת.

  python3 audio_qa.py mix.wav|film.mp4 [--target -14] [--tol 2] [--max-tp -1.0] [--noise -35] [--gap 1.5] [--json]
פלט: שורות OK/WARN/FAIL ו-(עם --json) אובייקט JSON אחד. קוד יציאה 1 אם יש FAIL.
מודדת: LUFS משולב, LRA, שיא (dBFS), mean/max volume, שתיקה בתחילה ובסוף, פערי שתיקה פנימיים מעל --gap שניות.
לא מחליפה האזנה בטלפון: היא בודקת מספרים בלבד.
"""
import argparse, json, re, subprocess, sys


def run(*c):
    return subprocess.run(c, capture_output=True, text=True)


def duration(path):
    r = run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path)
    try:
        return float(r.stdout.strip())
    except ValueError:
        sys.exit("FAIL לא ניתן לקרוא את הקובץ")


def has_audio(path):
    return "audio" in run("ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", path).stdout


def measure(path, noise, min_sil=0.5):
    af = f"ebur128=peak=true,volumedetect,silencedetect=noise={noise}dB:d={min_sil}"
    err = run("ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", af, "-f", "null", "-").stderr
    tail = err[err.rfind("Summary:"):] if "Summary:" in err else err
    out = {}
    for key, pat in (("lufs", r"\bI:\s+(-?[\d.]+) LUFS"), ("lra", r"LRA:\s+([\d.]+) LU"), ("peak", r"Peak:\s+(-?[\d.]+) dBFS"),
                     ("mean_db", r"mean_volume: (-?[\d.]+) dB"), ("max_db", r"max_volume: (-?[\d.]+) dB")):
        m = re.search(pat, tail if key in ("lufs", "lra", "peak") else err)
        out[key] = float(m.group(1)) if m else None
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", err)]
    out["silences"] = [[max(0.0, s), (ends[i] if i < len(ends) else None)] for i, s in enumerate(starts)]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--target", type=float, default=-14.0)
    ap.add_argument("--tol", type=float, default=2.0)
    ap.add_argument("--max-tp", type=float, default=-1.0)
    ap.add_argument("--noise", type=float, default=-35.0)
    ap.add_argument("--gap", type=float, default=1.5)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not has_audio(a.file):
        print("FAIL אין ערוץ שמע"); sys.exit(1)
    dur = duration(a.file)
    m = measure(a.file, a.noise)
    sil = [[s, (e if e is not None else dur)] for s, e in m.pop("silences")]
    lead = sil[0][1] - sil[0][0] if sil and sil[0][0] <= 0.05 else 0.0
    trail = sil[-1][1] - sil[-1][0] if sil and dur - sil[-1][1] <= 0.05 else 0.0
    inner = [[round(s, 2), round(e, 2), round(e - s, 2)] for s, e in sil
             if s > 0.05 and dur - e > 0.05 and e - s >= a.gap]
    rep, bad = [], 0

    def r(level, msg):
        nonlocal bad
        bad += level == "FAIL"
        rep.append(f"{level:4} {msg}")

    if m["lufs"] is None:
        r("FAIL", "לא נמדדה עוצמה (ebur128)")
    else:
        d = abs(m["lufs"] - a.target)
        r("OK" if d <= a.tol else "WARN", f"עוצמה משולבת {m['lufs']} LUFS (יעד {a.target} ±{a.tol}), LRA {m['lra']}")
    if m["peak"] is not None:
        r("OK" if m["peak"] <= a.max_tp else "FAIL", f"שיא {m['peak']} dBFS (מקסימום {a.max_tp})")
    if m["max_db"] is not None and m["max_db"] > -0.1:
        r("FAIL", "קליפינג: max_volume 0 dB")
    r("OK" if lead <= 1.5 else "WARN", f"שתיקה בתחילה {lead:.2f}s")
    r("OK" if trail <= 3.0 else "WARN", f"שתיקה בסוף {trail:.2f}s")
    r("OK" if not inner else "WARN", f"פערי שתיקה מעל {a.gap}s: " + (", ".join(f"{s}-{e} ({d}s)" for s, e, d in inner) if inner else "אין"))
    data = {"file": a.file, "duration": round(dur, 2), "lufs": m["lufs"], "lra": m["lra"], "peak_dbfs": m["peak"],
            "mean_db": m["mean_db"], "max_db": m["max_db"], "lead_silence": round(lead, 2), "trail_silence": round(trail, 2),
            "gaps": inner, "fail": bad}
    print("\n".join(rep))
    if a.json:
        print(json.dumps(data, ensure_ascii=False))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
