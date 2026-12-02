#!/usr/bin/env python3
"""כתוביות בעברית: בנייה מ-words.json ובדיקה (lint) של SRT. בלי רשת.

  python3 srt_tool.py build words.json --out subs.srt [--offsets offsets.json] [--max-chars 34] [--max-lines 2]
                      [--min-dur 0.7] [--max-dur 6] [--keep-niqqud] [--no-rlm]
  python3 srt_tool.py lint subs.srt [--max-chars 34] [--max-lines 2] [--min-dur 0.7] [--max-dur 6] [--max-cps 20]

build: words.json כמו ב-asr.py ({"p01":[{"w","s","e"}]}); offsets.json = {"p01": שניות תחילת הקטע בסרטון} (ברירת מחדל 0).
כללים: ניקוד מוסר כברירת מחדל (תצוגה), מקסימום שורות/תווים, משך מינימלי/מקסימלי, מרווח 2 פריימים (0.08s) בין כתוביות,
הכתובית נגמרת כ-0.2s אחרי המילה האחרונה ולא נכנסת על הבאה. סימן RLM בסוף כל שורה כדי שהפיסוק יישב בצד הנכון.
lint: חפיפות, משך, תווים בשורה, מספר שורות, קצב קריאה (תווים/שנייה). קוד יציאה 1 אם יש FAIL.
המספרים (34 תווים בשורה, 20 תווים/שנייה) הם נקודת פתיחה לעברית ולא מכוילים מול צופים: לאמת ברינדור.
"""
import argparse, json, re, sys

RLM = "‏"
NIQQUD = re.compile(r"[֑-ׇ]")
GAP = 0.08
TAIL = 0.2


def ts(t):
    t = max(0.0, t)
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def parse_ts(s):
    h, m, r = s.split(":")
    sec, ms = r.split(",")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000


def wrap(words, max_chars):
    lines, cur = [], ""
    for w in words:
        nxt = (cur + " " + w).strip()
        if cur and len(nxt) > max_chars:
            lines.append(cur); cur = w
        else:
            cur = nxt
    if cur:
        lines.append(cur)
    return lines


def build(a):
    data = json.load(open(a.words, encoding="utf-8"))
    offs = json.load(open(a.offsets, encoding="utf-8")) if a.offsets else {}
    cues = []
    for k, ws in data.items():
        off = float(offs.get(k, 0))
        cur, start = [], None
        for x in ws:
            w = x["w"] if a.keep_niqqud else NIQQUD.sub("", x["w"])
            if start is None:
                start = x["s"]
            cur.append((w, x["s"], x["e"]))
            text_len = len(" ".join(c[0] for c in cur))
            dur = x["e"] - start
            if text_len >= a.max_chars * a.max_lines * 0.9 or dur >= a.max_dur or re.search(r"[.!?]$", w):
                cues.append((off + start, off + x["e"], [c[0] for c in cur])); cur, start = [], None
        if cur:
            cues.append((off + start, off + cur[-1][2], [c[0] for c in cur]))
    out = []
    for i, (s, e, ws) in enumerate(cues):
        e = max(e + TAIL, s + a.min_dur)
        if i + 1 < len(cues):
            e = min(e, cues[i + 1][0] - GAP)
        e = max(e, s + 0.3)
        lines = wrap(ws, a.max_chars)
        while len(lines) > a.max_lines:
            lines = wrap(ws, int(a.max_chars * 1.4)); break
        text = "\n".join((ln + RLM) if not a.no_rlm else ln for ln in lines)
        out.append(f"{i + 1}\n{ts(s)} --> {ts(e)}\n{text}\n")
    open(a.out, "w", encoding="utf-8").write("\n".join(out))
    print(f"{len(out)} כתוביות -> {a.out}")


def lint(a):
    txt = open(a.srt, encoding="utf-8").read().replace("\r\n", "\n")
    blocks = [b for b in txt.strip().split("\n\n") if b.strip()]
    bad = warn = 0
    prev_end = -1.0
    for b in blocks:
        ln = b.split("\n")
        m = re.match(r"(\d+:\d+:\d+,\d+) --> (\d+:\d+:\d+,\d+)", ln[1] if len(ln) > 1 else "")
        if not m:
            print(f"FAIL כתובית {ln[0]}: שורת זמן לא תקינה"); bad += 1; continue
        s, e = parse_ts(m.group(1)), parse_ts(m.group(2))
        lines = [x.replace(RLM, "") for x in ln[2:]]
        chars = sum(len(NIQQUD.sub("", x)) for x in lines)
        dur = e - s
        issues = []
        if s < prev_end - 1e-6:
            issues.append(("FAIL", f"חפיפה עם הקודמת ({prev_end:.2f}>{s:.2f})"))
        if dur < a.min_dur:
            issues.append(("WARN", f"קצרה {dur:.2f}s"))
        if dur > a.max_dur:
            issues.append(("WARN", f"ארוכה {dur:.2f}s"))
        if len(lines) > a.max_lines:
            issues.append(("FAIL", f"{len(lines)} שורות"))
        for x in lines:
            if len(NIQQUD.sub("", x)) > a.max_chars:
                issues.append(("WARN", f"שורה ארוכה ({len(NIQQUD.sub('', x))} תווים)"))
        if dur > 0 and chars / dur > a.max_cps:
            issues.append(("WARN", f"קצב קריאה {chars / dur:.0f} תווים/ש'"))
        for lvl, msg in issues:
            print(f"{lvl} כתובית {ln[0]} ({m.group(1)}): {msg}")
            bad += lvl == "FAIL"; warn += lvl == "WARN"
        prev_end = e
    print(f"{len(blocks)} כתוביות, {bad} FAIL, {warn} WARN")
    sys.exit(1 if bad else 0)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    for name in ("build", "lint"):
        p = sp.add_parser(name)
        p.add_argument("words" if name == "build" else "srt")
        p.add_argument("--max-chars", type=int, default=34)
        p.add_argument("--max-lines", type=int, default=2)
        p.add_argument("--min-dur", type=float, default=0.7)
        p.add_argument("--max-dur", type=float, default=6.0)
        if name == "build":
            p.add_argument("--out", default="subs.srt"); p.add_argument("--offsets")
            p.add_argument("--keep-niqqud", action="store_true"); p.add_argument("--no-rlm", action="store_true")
        else:
            p.add_argument("--max-cps", type=float, default=20.0)
    a = ap.parse_args()
    build(a) if a.cmd == "build" else lint(a)


if __name__ == "__main__":
    main()
