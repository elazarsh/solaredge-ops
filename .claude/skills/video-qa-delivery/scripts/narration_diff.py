#!/usr/bin/env python3
"""השוואת תמלול ASR לתסריט מילה-מילה, עם זמנים ו-WER. בלי רשת (עובדת על words.json קיים).

  python3 narration_diff.py narr.md|narr.json words.json [--json] [--max-wer 0.05]
פורמט words.json כמו ב-hebrew-narration/scripts/asr.py: {"p01": [{"w":..,"s":..,"e":..}, ...]}.
נרמול: בלי ניקוד, מקף מאקף/מקף ארוך לרווח, בלי פיסוק; ספרות מול מילים (תשע/9) מסומנות כ"חשד ASR", לא כשגיאה.
כל הבדל = להקשיב לקטע בזמן שמוצג, לא לסמוך על ה-ASR בלבד. פלט להמשך: רשימת מילים לתיקון בודד (tts.py).
קוד יציאה 1 אם WER כולל מעל --max-wer.
"""
import argparse, difflib, json, re, sys

DIGIT_WORDS = {"אחד": "1", "אחת": "1", "שתיים": "2", "שניים": "2", "שלוש": "3", "שלושה": "3", "ארבע": "4", "ארבעה": "4",
               "חמש": "5", "חמישה": "5", "שש": "6", "שישה": "6", "שבע": "7", "שבעה": "7", "שמונה": "8", "תשע": "9",
               "תשעה": "9", "עשר": "10", "עשרה": "10"}


def norm(t):
    t = re.sub(r"[֑-ׇ]", "", t).replace("־", " ").replace("—", " ").replace("–", " ")
    return re.sub(r"[^\wא-ת ]", " ", t).split()


def load_items(path):
    txt = open(path, encoding="utf-8").read()
    if path.endswith(".json"):
        return json.loads(txt)
    return {f"p{i:02d}": p for i, p in enumerate([p.strip() for p in txt.split("\n\n") if p.strip()], 1)}


def suspicious(exp, got):
    return len(exp) == 1 and len(got) == 1 and (DIGIT_WORDS.get(exp[0]) == got[0] or DIGIT_WORDS.get(got[0]) == exp[0])


def diff_key(txt, words):
    ref = norm(txt)
    hyp_items = [(n, x["s"], x["e"]) for x in words for n in norm(x["w"])]
    hyp = [h[0] for h in hyp_items]
    ops = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ref, hyp, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        exp, got = ref[i1:i2], hyp[j1:j2]
        near = hyp_items[min(j1, len(hyp_items) - 1)] if hyp_items else None
        t = (hyp_items[j1][1] if j1 < len(hyp_items) else (near[2] if near else None))
        ops.append({"type": tag, "expected": exp, "heard": got, "at": t, "asr_suspect": suspicious(exp, got)})
    errs = sum(max(len(o["expected"]), len(o["heard"])) for o in ops if not o["asr_suspect"])
    return ref, ops, errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("text")
    ap.add_argument("words")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-wer", type=float, default=0.05)
    a = ap.parse_args()
    items, words = load_items(a.text), json.load(open(a.words, encoding="utf-8"))
    total_ref = total_err = 0
    result = {}
    for k, txt in items.items():
        if k not in words:
            print(f"WARN {k}: אין תמלול"); continue
        ref, ops, errs = diff_key(txt, words[k])
        total_ref += len(ref); total_err += errs
        wer = errs / len(ref) if ref else 0.0
        result[k] = {"words": len(ref), "wer": round(wer, 3), "diffs": ops}
        print(f"{'OK  ' if not ops else 'CHECK'} {k} מילים={len(ref)} WER={wer:.3f}")
        for o in ops:
            at = f"@{o['at']:.2f}s" if o["at"] is not None else ""
            flag = " (חשד ASR: ספרה/מילה)" if o["asr_suspect"] else ""
            print(f"     {o['type']:7} צפוי={' '.join(o['expected'])!r} נשמע={' '.join(o['heard'])!r} {at}{flag}")
    wer_all = total_err / total_ref if total_ref else 0.0
    print(f"\nWER כולל {wer_all:.3f} על {total_ref} מילים (סף {a.max_wer}). כל הבדל: להקשיב בזמן המצוין.")
    if a.json:
        print(json.dumps({"wer": round(wer_all, 4), "keys": result}, ensure_ascii=False))
    sys.exit(1 if wer_all > a.max_wer else 0)


if __name__ == "__main__":
    main()
