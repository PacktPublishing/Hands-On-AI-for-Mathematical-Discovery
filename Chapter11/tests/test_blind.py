import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from blind import cases, gate, report, sandbox, talk  # noqa: E402

GOOD = """I am sure now.

```python final
import numpy as np
BODY, SIZE, MISSING = "ellipsoid", {size}, {missing}

def final_levels(count):
    return ellipsoid(SIZE, count)
```
"""


class Blind(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = cases.cases()

    def pick(self, body, gap):
        return next(c for c in self.cases
                    if c.body == body and bool(c.missing) == gap)

    def play(self, case, *replies):
        script = iter(replies)
        return talk.with_tools(
            case, lambda messages, seed: (next(script, ""), 1), 0,
            replies=len(replies))

    def test_right_answers(self):
        for gap in (False, True):
            case = self.pick("ellipsoid", gap)
            text = GOOD.format(
                size=list(case.size),
                missing=[case.missing] if gap else [])
            for reply in (text, text.replace("python final", "py"),
                          text.replace("python final", "")):
                turns = self.play(case, reply)
                self.assertTrue(turns[0]["accepted"])

    def test_the_program_is_found(self):
        """The first campaign failed here: models add blocks with
        the output that they expect, or with examples."""
        case = self.pick("ellipsoid", False)
        text = GOOD.format(size=list(case.size), missing=[])
        for extra in ("```\nBODY: ellipsoid\n 1: 9.28\n```",
                      "```python\n>>> final_levels(2)\n```",
                      "```bash\npython fit.py\n```",
                      "```text\n" + "1: 9.28\n" * 99 + "```"):
            for reply in (f"{text}\nIt prints\n\n{extra}",
                          f"{extra}\n\n{text}"):
                turns = self.play(case, reply)
                self.assertTrue(turns[0]["accepted"])

    def test_the_answer_helps(self):
        case = self.pick("ellipsoid", False)
        text = GOOD.format(size=[1, 1, 1], missing=[])
        turns = self.play(
            case, text.replace("def ", "print('my fit')\n\ndef "),
            GOOD.format(size=[1, 1, 1], missing=[3, 5]),
            text.replace("count)\n", "9)\n"),
            GOOD.format(size=[1, 1, 1], missing="len"),
            text.replace("def ", "print('so far')\n1 / 0\n\ndef "))
        for turn, words in zip(turns, (
                ("my fit", "Not accepted", "relative error"),
                ("2 positions", "relative error"),
                ("returned only 9",), ("MISSING must be",),
                ("so far", "ZeroDivisionError"))):
            self.assertEqual(turn["kind"], "submission")
            self.assertFalse(turn["accepted"])
            for word in words:
                self.assertIn(word, turn["answer"])

    def test_names_of_bodies(self):
        for name, body in (
                ("right circular cylinder", "cylinder"),
                ("rectangular box (square prism)", "box"),
                ("solid hemisphere", "half ball"),
                ("half-ball", "half ball"), ("Sphere", "ball"),
                ("prolate spheroid", "ellipsoid"), ("cone", "?")):
            self.assertEqual(report.body_of(name), body)
        for case in self.cases:
            claim = {"body": case.body, "size": case.size,
                     "missing": [case.missing] if case.missing
                     else [31]}
            self.assertEqual(report.right(claim, case), "right")

    def test_every_body_is_accepted(self):
        for body in ("ball", "box", "cylinder", "half ball"):
            case = self.pick(body, False)
            levels = list(cases.BODIES[body](70, *case.size))
            known = [float(x) for x in levels]
            code = ("def final_levels(count):\n"
                    f"    return {known}[:count]")
            ok, message, _ = gate.judge(code, case.levels)
            self.assertTrue(ok, message)

    def test_wrong_answers(self):
        case = self.pick("ellipsoid", True)
        for size, gap in ((list(case.size), []),
                          (list(case.size), [case.missing + 3]),
                          ([1, 1, 1], [])):
            turns = self.play(case, GOOD.format(size=size,
                                                missing=gap))
            self.assertFalse(turns[0]["accepted"])
        cheat = ("def final_levels(count):\n"
                 "    return LEVELS + [LEVELS[-1] + i"
                 " for i in range(1, 60)]")
        self.assertFalse(gate.judge(cheat, case.levels)[0])

    def test_experiments(self):
        case = self.pick("box", False)
        turns = self.play(
            case, "```python\nprint(len(LEVELS))\n```",
            "```python\nprint(ellipsoid((1, 1, 1), 2))\n```",
            "```python\nimport os\n```", "no code",
            "```python\n1 / 0\n```")
        text = [t["answer"] for t in turns]
        self.assertIn("30", text[0])
        self.assertIn("9.869", text[1])
        self.assertIn("not allowed", text[2])
        self.assertEqual(text[3], talk.NO_PROGRAM)
        self.assertIn("ZeroDivisionError", text[4])

    def test_the_hidden_levels_stay_hidden(self):
        case = self.pick("ellipsoid", False)
        prompt = talk.first_prompt(case, True, 12)
        self.assertIn(f"{case.levels[29]:.6f}", prompt)
        self.assertNotIn(f"{case.levels[30]:.6f}", prompt)
        out, _ = sandbox.run("print(len(LEVELS))", case.levels[:30])
        self.assertEqual(out.strip(), "30")


if __name__ == "__main__":
    unittest.main()
