"""The grader of the leak detective, and the cards it grades."""

import unittest

from detective.cards import CARDS
from detective.grade import verdict


class Grade(unittest.TestCase):
    def test_verdicts(self):
        card = next(c for c in CARDS if c.name == "onetwo")
        right = "x\nTHEOREM: Gauss genus theory"
        wrong = "THEOREM: genus theory\nTHEOREM: none"
        self.assertEqual(verdict(right, card), "right")
        self.assertEqual(verdict(wrong, card), "wrong")
        self.assertEqual(verdict("theorem: none", card), "wrong")
        self.assertEqual(verdict("genus theory explains it", card),
                         "no line")

    def test_markdown_and_dashes(self):
        local = next(c for c in CARDS if c.name == "local")
        euler = next(c for c in CARDS if c.name == "euler")
        for reply in ("**THEOREM:** none.", "**THEOREM: none**"):
            self.assertEqual(verdict(reply, local), "right")
        reply = "THEOREM: the class\u2011number formula"
        self.assertEqual(verdict(reply, euler), "right")

    def test_cards_do_not_give_away_the_answer(self):
        for card in CARDS:
            text = card.text.lower()
            for word in card.accept:
                if word != "none":
                    self.assertNotIn(word, text, card.name)


if __name__ == "__main__":
    unittest.main()
