"""The critic: a claim must be readable, new to this run, and, if
the book already has a result about it, a person decides whether
that result settles it."""


class Critic:
    def __init__(self, problem):
        self.problem, self.keys = problem, {}
        self.library = {problem.key(problem.parse(t)): (t, ref)
                        for t, ref in problem.library.items()}

    def review(self, text, source):
        """(verdict, key or reason, claim, library entry): verdict
        'rejected', 'duplicate' or 'accepted'."""
        try:
            c = self.problem.parse(text, source)
        except ValueError as e:  # ParseError is a ValueError
            return "rejected", str(e), None, None
        key = self.problem.key(c)
        if key in self.keys:
            return "duplicate", key, c, None
        return "accepted", key, c, self.library.get(key)

    def remember(self, key, claim_id):
        self.keys[key] = claim_id
