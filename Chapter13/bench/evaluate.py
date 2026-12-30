"""Score a run against the oracle. Soundness: no evidence record is
contradicted within its scope. Completeness: the share of the
claims that fail within the run's reach that the run refuted."""

import tempfile

from bench.oracle import gap_function, one_tree

TOL = 1e-9


def score(orch, labels, top):
    """A dict of counts, and the rows that contradict the oracle."""
    lo, hi = orch.pol.census
    reach = min(orch.pol.search[1], top)
    wrong, missed, found, failing = [], [], 0, 0
    with tempfile.TemporaryDirectory() as tmp:
        for k in orch.claims.values():
            lab = labels.get(k["text"])
            first = lab and lab["first_fail"]
            for e in k["evidence"]:
                s = e.scope
                if e.verdict == "fails" and isinstance(
                        s.get("witness"), list):
                    vals = one_tree(s["witness"], tmp)
                    g = gap_function(k["text"])(
                        *[vals[x] for x in vals])
                    if not g < -TOL:
                        wrong.append((k["id"], e.level, "witness"))
                if e.verdict == "holds" and s.get("all") \
                        and "n" in s and first is not None \
                        and s["n"][0] <= first <= s["n"][1]:
                    wrong.append((k["id"], e.level, s["n"]))
            if first is not None and first <= reach:
                failing += 1
                refuted = any(e.verdict == "fails" and e.level >= 4
                              for e in k["evidence"])
                found += refuted
                if not refuted:
                    missed.append((k["id"], first))
    return {"claims": len(orch.claims), "fail_in_reach": failing,
            "refuted_of_those": found, "missed": missed,
            "contradicted": wrong}
