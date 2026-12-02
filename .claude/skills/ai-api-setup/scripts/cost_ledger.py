#!/usr/bin/env python3
"""פנקס עלויות לסרטון: הערכה -> שריון -> הוצאה בפועל, עם תקרה וסף אישור. קובץ JSON אחד, בלי רשת.

  python3 cost_ledger.py init   --file cost_log.json --cap 5.00 [--approval 0.50] [--reserve-pct 0.10]
  python3 cost_ledger.py reserve --file cost_log.json --id veo-s01 --tool veo --usd 0.40 [--note "סצנה 1, דוגמה"]
  python3 cost_ledger.py settle  --file cost_log.json --id veo-s01 --usd 0.38     # הוצאה בפועל
  python3 cost_ledger.py release --file cost_log.json --id veo-s01                # ביטול שריון (נכשל/לא בוצע)
  python3 cost_ledger.py status  --file cost_log.json

reserve נכשל (קוד יציאה 2) כשצריך אישור משתמש: פעולה מעל סף האישור, שימוש ראשון בכלי בתשלום, או חריגה מהתקרה
(הצטברות שריונות והוצאות + שמירת --reserve-pct מהתקרה). האישור נרשם ב-`--approved` (אחרי שהמשתמש אמר כן).
settle שמדווח הוצאה שחורגת מההערכה ביותר מ-30% מסומן DRIFT. הכלי לא מבצע קריאות בתשלום ולא מחליט במקומך.
"""
import argparse, json, os, sys, time


def load(p):
    if not os.path.exists(p):
        sys.exit(f"אין {p}: להריץ init קודם")
    return json.load(open(p, encoding="utf-8"))


def save(p, d):
    tmp = p + ".tmp"
    json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    os.replace(tmp, p)


def totals(d):
    spent = sum(e["actual"] for e in d["entries"] if e["status"] == "settled")
    reserved = sum(e["estimate"] for e in d["entries"] if e["status"] == "reserved")
    return spent, reserved


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    for n in ("init", "reserve", "settle", "release", "status"):
        p = sp.add_parser(n)
        p.add_argument("--file", default="cost_log.json")
        if n == "init":
            p.add_argument("--cap", type=float, required=True); p.add_argument("--approval", type=float, default=0.5)
            p.add_argument("--reserve-pct", type=float, default=0.10)
        if n in ("reserve", "settle", "release"):
            p.add_argument("--id", required=True)
        if n == "reserve":
            p.add_argument("--tool", required=True); p.add_argument("--usd", type=float, required=True)
            p.add_argument("--note", default=""); p.add_argument("--approved", action="store_true")
        if n == "settle":
            p.add_argument("--usd", type=float, required=True)
    a = ap.parse_args()

    if a.cmd == "init":
        save(a.file, {"cap_usd": a.cap, "approval_usd": a.approval, "reserve_pct": a.reserve_pct, "tools_seen": [], "entries": []})
        print(f"נוצר {a.file}: תקרה ${a.cap:.2f}, אישור מעל ${a.approval:.2f}"); return
    d = load(a.file)
    spent, reserved = totals(d)
    if a.cmd == "status":
        free = d["cap_usd"] * (1 - d["reserve_pct"]) - spent - reserved
        print(f"תקרה ${d['cap_usd']:.2f} | הוצא ${spent:.2f} | משוריין ${reserved:.2f} | פנוי (אחרי שמירה {d['reserve_pct']:.0%}) ${free:.2f}")
        for e in d["entries"]:
            print(f"  {e['status']:8} {e['id']:16} {e['tool']:10} הערכה ${e['estimate']:.2f}" + (f" בפועל ${e['actual']:.2f}" if e['status'] == 'settled' else "") + (" DRIFT" if e.get("drift") else ""))
        return
    ent = next((e for e in d["entries"] if e["id"] == a.id), None)
    if a.cmd == "reserve":
        if ent:
            sys.exit(f"{a.id} כבר קיים ({ent['status']})")
        reasons = []
        if a.usd > d["approval_usd"]:
            reasons.append(f"פעולה ${a.usd:.2f} מעל סף האישור ${d['approval_usd']:.2f}")
        if a.tool not in d["tools_seen"]:
            reasons.append(f"שימוש ראשון בכלי {a.tool}")
        if spent + reserved + a.usd > d["cap_usd"] * (1 - d["reserve_pct"]):
            reasons.append(f"חריגה מהתקרה (${spent + reserved + a.usd:.2f} מול ${d['cap_usd'] * (1 - d['reserve_pct']):.2f} פנוי)")
        if reasons and not a.approved:
            print("נדרש אישור משתמש: " + "; ".join(reasons) + ". לא שוריין. אחרי אישור: --approved"); sys.exit(2)
        if a.tool not in d["tools_seen"]:
            d["tools_seen"].append(a.tool)
        d["entries"].append({"id": a.id, "tool": a.tool, "estimate": a.usd, "actual": 0.0, "status": "reserved",
                             "note": a.note, "approved": bool(reasons), "t": int(time.time())})
        save(a.file, d); print(f"שוריין {a.id} ${a.usd:.2f}"); return
    if not ent:
        sys.exit(f"אין {a.id}")
    if a.cmd == "settle":
        ent["actual"], ent["status"] = a.usd, "settled"
        ent["drift"] = ent["estimate"] > 0 and a.usd > ent["estimate"] * 1.3
        save(a.file, d); print(f"נסגר {a.id} ${a.usd:.2f}" + (" DRIFT: חריגה מעל 30% מההערכה, לדווח למשתמש" if ent["drift"] else ""))
    elif a.cmd == "release":
        ent["status"] = "released"; save(a.file, d); print(f"שוחרר {a.id}")


if __name__ == "__main__":
    main()
