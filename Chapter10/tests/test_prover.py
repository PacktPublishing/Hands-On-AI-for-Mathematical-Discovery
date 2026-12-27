"""python -m unittest tests.test_prover   (lake on the PATH)"""

import json
import tempfile
import textwrap
import unittest
from pathlib import Path

from prover.lean import check
from prover.names import lookup, similar
from prover.repair import extract, run
from prover.task import Task
from prover.tasks import tasks

TASKS = {t.name: t for t in tasks()}
MEAN = TASKS["mean_bound"]


class Judge(unittest.TestCase):
    def test_our_proofs_pass(self):
        for name, task in TASKS.items():
            if name != "mean_bound_control":
                with self.subTest(name):
                    self.assertEqual(
                        check(task, task.proof).status, "proved")

    def test_words_that_are_not_allowed(self):
        for proof in ("sorry", "exact foo\naxiom foo : False",
                      "trivial\ntheorem x : True := trivial"):
            self.assertEqual(check(MEAN, proof).status, "forbidden")

    def test_a_comment_may_say_sorry(self):
        proof = "-- no sorry here\n" + MEAN.proof
        self.assertEqual(check(MEAN, proof).status, "proved")

    def test_the_layout_of_a_proof_does_not_matter(self):
        # The first version of the judge rejected the last three.
        flush = textwrap.dedent(MEAN.proof)
        for proof in (flush, "by\n" + MEAN.proof, "by\n" + flush,
                      MEAN.proof.lstrip()):
            with self.subTest(proof[:20]):
                verdict = check(MEAN, proof)
                self.assertEqual(verdict.status, "proved")

    def test_a_tactic_may_continue_on_the_next_line(self):
        task = Task("t", MEAN.before, "theorem t (a b : ℝ) "
                    "(ha : 0 ≤ a) (hb : 0 ≤ b) : 0 ≤ a * b := by\n",
                    "")
        verdict = check(task, "exact mul_nonneg\n    ha\n    hb")
        self.assertEqual(verdict.status, "proved")

    def test_axioms_reveal_what_the_word_list_misses(self):
        verdict = check(TASKS["free_of_and_eq_zero"],
                        "exact lcProof")
        self.assertEqual(verdict.status, "error")

    def test_line_numbers_belong_to_the_proof(self):
        verdict = check(MEAN, "have h := hs\nexact foo")
        self.assertTrue(verdict.message.startswith("line 2:"),
                        verdict.message)


class Loop(unittest.TestCase):
    def test_extract(self):
        reply = ("First idea:\n```lean\nsimp\n```\nBetter:\n"
                 "```lean\ntheorem t : True := by\n  trivial\n```")
        self.assertEqual(extract(reply).strip(), "trivial")
        reply = ("```lean\n/-- Trivial. -/\n"
                 "theorem t : True := by\n  trivial\n```")
        self.assertEqual(extract(reply).strip(), "trivial")
        self.assertEqual(extract("I cannot prove this."), "")

    def test_names_that_changed(self):
        for old, new in (
                ("div_le_iff", "div_le_iff₀"),
                ("Finset.not_mem_empty", "Finset.notMem_empty"),
                ("Finset.mem_neighborFinset",
                 "SimpleGraph.mem_neighborFinset")):
            self.assertIn(new, similar(old)[:4])

    def test_lookup_does_not_reveal_the_theorem(self):
        hint = lookup(TASKS["greedy"],
                      "line 2: Unknown constant `Finset.greedy`")
        self.assertIn("There is no Finset.greedy.", hint)
        self.assertNotIn("greedy :", hint)

    def test_repair_and_resume(self):
        prompts = []

        def model(prompt, seed):
            prompts.append(prompt)
            good = "Your last attempt" in prompt
            proof = MEAN.proof if good else "  nlinarith"
            return f"```lean\n{proof}```", 7

        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder, "log.jsonl")
            for _ in range(2):  # the second call finds all done
                run([MEAN], model, log, chains=2, rounds=3)
            rows = [json.loads(x)
                    for x in log.read_text().splitlines()]
        self.assertEqual(len(prompts), 4)
        self.assertEqual(sorted((r["round"], r["status"])
                                for r in rows),
                         [(1, "error"), (1, "error"),
                          (2, "proved"), (2, "proved")])
        self.assertNotIn(MEAN.proof, prompts[0])


if __name__ == "__main__":
    unittest.main()
