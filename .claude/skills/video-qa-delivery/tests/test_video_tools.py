"""בדיקות לכלים הדטרמיניסטיים: audio_qa, narration_diff, srt_tool, cost_ledger. הרצה: python3 -m unittest discover -s .claude/skills/video-qa-delivery/tests"""
import json, os, subprocess, sys, tempfile, unittest

SK = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
QA = os.path.join(SK, "video-qa-delivery", "scripts")
COST = os.path.join(SK, "ai-api-setup", "scripts", "cost_ledger.py")


def run(*a):
    return subprocess.run([sys.executable, "-I", *a], capture_output=True, text=True)


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def p(self, n):
        return os.path.join(self.d, n)

    def test_audio_qa(self):
        w = self.p("a.wav")
        fc = ("anullsrc=r=44100:cl=mono,atrim=0:1[a];sine=f=440:d=3,aformat=sample_rates=44100:channel_layouts=mono[b];"
              "anullsrc=r=44100:cl=mono,atrim=0:2[c];sine=f=440:d=3,aformat=sample_rates=44100:channel_layouts=mono[e];"
              "anullsrc=r=44100:cl=mono,atrim=0:1[f];[a][b][c][e][f]concat=n=5:v=0:a=1,volume=0.3[o]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-filter_complex", fc, "-map", "[o]", w], check=True)
        r = run(os.path.join(QA, "audio_qa.py"), w, "--json")
        out = r.stdout
        data = json.loads(out.strip().splitlines()[-1])
        self.assertAlmostEqual(data["lead_silence"], 1.0, delta=0.3)
        self.assertEqual(len(data["gaps"]), 1)
        self.assertAlmostEqual(data["gaps"][0][2], 2.0, delta=0.3)
        self.assertIsNotNone(data["lufs"])

    def test_audio_qa_no_audio(self):
        v = self.p("v.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=64x64:d=1", v], check=True)
        r = run(os.path.join(QA, "audio_qa.py"), v)
        self.assertEqual(r.returncode, 1)

    def test_narration_diff(self):
        txt = self.p("n.json")
        json.dump({"p01": "שָׁלוֹם עולם יש תשע סצנות"}, open(txt, "w", encoding="utf-8"), ensure_ascii=False)
        wj = self.p("w.json")
        json.dump({"p01": [{"w": "שלום", "s": 0, "e": .5}, {"w": "עולם", "s": .5, "e": 1}, {"w": "יש", "s": 1, "e": 1.2},
                           {"w": "9", "s": 1.2, "e": 1.5}, {"w": "סצנות", "s": 1.5, "e": 2}]}, open(wj, "w", encoding="utf-8"), ensure_ascii=False)
        r = run(os.path.join(QA, "narration_diff.py"), txt, wj, "--json")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("חשד ASR", r.stdout)
        json.dump({"p01": [{"w": "שלום", "s": 0, "e": .5}, {"w": "בית", "s": .5, "e": 1}, {"w": "יש", "s": 1, "e": 1.2},
                           {"w": "9", "s": 1.2, "e": 1.5}, {"w": "סצנות", "s": 1.5, "e": 2}]}, open(wj, "w", encoding="utf-8"), ensure_ascii=False)
        r = run(os.path.join(QA, "narration_diff.py"), txt, wj, "--max-wer", "0.1")
        self.assertEqual(r.returncode, 1)
        self.assertIn("@0.50s", r.stdout)

    def test_srt_build_and_lint(self):
        wj, srt = self.p("w.json"), self.p("s.srt")
        words = [{"w": w, "s": i * .4, "e": i * .4 + .35} for i, w in enumerate("זה משפט ארוך מאוד של כתוביות בעברית שצריך לשבור לשורות. ועוד משפט קצר".split())]
        json.dump({"p01": words}, open(wj, "w", encoding="utf-8"), ensure_ascii=False)
        b = run(os.path.join(QA, "srt_tool.py"), "build", wj, "--out", srt)
        self.assertEqual(b.returncode, 0, b.stderr)
        l = run(os.path.join(QA, "srt_tool.py"), "lint", srt)
        self.assertEqual(l.returncode, 0, l.stdout)
        bad = self.p("bad.srt")
        open(bad, "w", encoding="utf-8").write("1\n00:00:00,000 --> 00:00:02,000\nא\n\n2\n00:00:01,000 --> 00:00:03,000\nב\n")
        l = run(os.path.join(QA, "srt_tool.py"), "lint", bad)
        self.assertEqual(l.returncode, 1)
        self.assertIn("חפיפה", l.stdout)

    def test_cost_ledger(self):
        f = self.p("c.json")
        self.assertEqual(run(COST, "init", "--file", f, "--cap", "1.00", "--approval", "0.5").returncode, 0)
        r = run(COST, "reserve", "--file", f, "--id", "a", "--tool", "veo", "--usd", "0.2")
        self.assertEqual(r.returncode, 2)  # שימוש ראשון בכלי
        self.assertEqual(run(COST, "reserve", "--file", f, "--id", "a", "--tool", "veo", "--usd", "0.2", "--approved").returncode, 0)
        self.assertEqual(run(COST, "reserve", "--file", f, "--id", "b", "--tool", "veo", "--usd", "0.2").returncode, 0)
        self.assertEqual(run(COST, "reserve", "--file", f, "--id", "c", "--tool", "veo", "--usd", "0.6").returncode, 2)  # מעל סף ותקרה
        s = run(COST, "settle", "--file", f, "--id", "a", "--usd", "0.3")
        self.assertIn("DRIFT", s.stdout)
        self.assertEqual(run(COST, "release", "--file", f, "--id", "b").returncode, 0)
        self.assertIn("הוצא $0.30", run(COST, "status", "--file", f).stdout)


if __name__ == "__main__":
    unittest.main()
