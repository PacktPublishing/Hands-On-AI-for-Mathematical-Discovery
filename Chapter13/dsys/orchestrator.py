"""The orchestrator: rounds of generation, the critic, and for each
claim a pipeline of steps whose evidence must pass the gates. Every
change of state is a ledger entry and is applied by one function,
so a crashed run resumes where it stopped and a replay of the
generator's output takes the same steps."""

import time

from . import book
from .evidence import Evidence, Level, status
from .gates import admit
from .human import card
from .ledger import Ledger, Store

HOLDS, FAILS = "holds", "fails"
PIPELINE = ("census", "certify-census", "search")


class Orchestrator:
    def __init__(self, problem, generator, critic, policy, root,
                 formal=None):
        self.p, self.gen, self.critic = problem, generator, critic
        self.pol, self.lean = policy, formal
        self.store, self.ledger = Store(root), Ledger(root)
        self.claims, self.cards, self.decided = {}, [], {}
        self.round, self.tokens, self.stopped = 0, 0, None
        self.queue, self.asked, self.approved = [], set(), set()
        self.history = []
        for e in self.ledger.entries:
            self.apply(e)

    # -- state: changed only by apply() -------------------------
    def do(self, step, actor, claim=None, seconds=0.0, **out):
        e = self.ledger.record(step, actor, claim,
                               {"s": round(seconds, 3)}, **out)
        self.apply(e)
        return e

    def apply(self, e):
        out, cid, step = e["out"], e["claim"], e["step"]
        if step == "generate":
            self.asked.add(out["round"])
            self.queue = [tuple(p) for p in out["proposals"]]
            self.tokens += out["tokens"]
        elif step == "review":
            self.queue.pop(0)
            if out["verdict"] == "accepted":
                self.register(cid, out)
        elif step == "escalate":
            self.cards.append(out["card"])
        elif step == "round":
            self.round = out["round"]
            self.history.append(out["new"])
        elif step == "stop":
            self.stopped = out["reason"]
        elif step == "decide":
            self.decided[out["card"]] = out
            self.decision(out, e["actor"], cid)
        elif cid in self.claims:  # a step of a claim's pipeline
            k = self.claims[cid]
            k["done"].add(step)
            for r in out.get("withdraw", []):
                k["evidence"].remove(_ev(r))
                k["withdrawn"].append(_ev(r))
            k["evidence"] += map(_ev, out.get("evidence", []))
            k["pending"] += [_ev(r) for r in out.get("pending", [])]
            for name in ("witness", "cert", "disputed"):
                if name in out:
                    k[name] = out[name]

    def register(self, cid, out):
        self.claims[cid] = {
            "id": cid, "text": out["text"], "source": out["source"],
            "round": out["round"],
            "c": self.p.parse(out["text"], out["source"]),
            "evidence": [], "pending": [], "withdrawn": [],
            "done": set(), "witness": None, "cert": None,
            "disputed": False, "tags": []}
        self.critic.remember(out["key"], cid)

    def decision(self, out, actor, cid):
        kind, d = out["kind"], out["decision"]
        k = self.claims.get(cid)
        if kind == "template" and d == "approve":
            self.approved.add(out["template"])
        for c in self.claims.values():
            keep = []
            for e in c["pending"]:
                if d == "approve" and e.row() in out["records"]:
                    c["evidence"].append(Evidence(
                        e.verdict, e.level, e.scope, e.by, actor,
                        e.artifact))
                else:
                    keep.append(e)
            c["pending"] = keep
        if kind == "library" and d in (HOLDS, FAILS):
            scope = {"all": True, "ref": out["ref"]}
            if d == FAILS:
                scope["witness"] = out["ref"]
            k["evidence"].append(Evidence(
                d, Level.FORMALLY_VERIFIED, scope, "library", actor,
                out["artifact"]))
        if kind == "survivors":
            for cid, tag in d.items():
                self.claims[cid]["tags"].append(tag)

    # -- the loop ----------------------------------------------
    def run(self, **config):
        if not self.ledger.entries:
            self.do("start", "orchestrator", policy=self.pol.row(),
                    problem=self.p.name, book=book.fingerprint(),
                    **config)
        while self.stopped is None:
            r = self.round + 1
            if r not in self.asked:
                self.generate(r)
            while self.queue:
                self.review(r)
            for cid in sorted(self.claims):
                if self.claims[cid]["round"] != r:
                    continue
                while (step := self.next_step(cid)) is not None:
                    t0 = time.perf_counter()
                    out = getattr(self, step.replace("-", "_"))(cid)
                    self.do(step, out.pop("actor"), cid,
                            time.perf_counter() - t0, **out)
            self.finish(r)
        return self.table()

    def generate(self, r):
        t0 = time.perf_counter()
        raw, tokens = self.gen.ask(r, self.feedback())
        proposals, alerts = self.gen.read(raw)
        top = self.p.prompt_scope(raw)  # largest n shown to it
        if top is not None and top > self.pol.census[1]:
            alerts.append(f"the prompt shows trees with n = {top},"
                          " beyond the census; proposals refused")
            proposals = []
        self.do("generate", "generator", None,
                time.perf_counter() - t0, round=r,
                raw=self.store.put(raw), tokens=tokens,
                proposals=proposals, alerts=alerts)
        for a in alerts:
            self.escalate("alert", None, round=r, alert=a)

    def review(self, r):
        t0 = time.perf_counter()
        text, source = self.queue[0]
        verdict, key, c, lib = self.critic.review(text, source)
        cid = (f"C{len(self.claims) + 1:03d}"
               if verdict == "accepted" else None)
        of = (self.critic.keys.get(key) if verdict == "duplicate"
              else None)
        self.do("review", "critic", cid, time.perf_counter() - t0,
                round=r, text=text, source=source, verdict=verdict,
                key=key, of=of)
        if lib:
            ref = self.store.put({"statement": lib[0],
                                  "result": lib[1]})
            self.escalate("library", cid, claimed=text,
                          result=lib[1], artifact=ref)

    def next_step(self, cid):
        k = self.claims[cid]
        done = k["done"]
        if k["disputed"]:
            return None
        if "support" not in done:
            return "support"
        if k["witness"] is not None:
            if "certify-witness" not in done:
                return "certify-witness"
            if (self.lean and self.pol.formal
                    and "formal" not in done):
                return "formal"
            return None
        return next((s for s in PIPELINE if s not in done), None)

    # -- the steps: each returns the out of its ledger entry ---
    def evidence(self, cid, *records, actor):
        """Run the records through the gates, and hold back what
        the level of autonomy leaves to a person."""
        k = self.claims[cid]
        out = {"actor": actor, "evidence": [], "refused": [],
               "pending": []}
        for e in records:
            ok, why = admit(e, k["source"])
            if not ok:
                out["refused"].append(e.row() | {"why": why})
            elif self.pol.needs_human(e.level):
                out["pending"].append(e.row())
                self.escalate("promotion", cid, claimed=k["text"],
                              record=e.row())
            else:
                out["evidence"].append(e.row())
        return out

    def about(self, cid, actor, claimed):
        """A result about another claim: refuse it, and stop."""
        self.escalate("disagreement", cid,
                      claimed=self.claims[cid]["text"],
                      found=f"{actor} returned a result about "
                      f"'{claimed}'")
        return {"actor": actor, "disputed": True}

    def witness_or(self, cid, actor, w, holds, rows):
        if w is not None:
            e = Evidence(FAILS, Level.VALIDATED,
                         {"witness": w, "n": self.p.size(w)}, actor)
            return self.evidence(cid, e, actor=actor) | {
                "witness": w, "rows": rows}
        return self.evidence(cid, holds, actor=actor) | {
            "rows": rows}

    def support(self, cid):
        k, lo = self.claims[cid], self.pol.census[0]
        w, rows, of = self.p.census(k["c"], lo, self.pol.support)
        if of != k["text"]:
            return self.about(cid, "critic", of)
        e = Evidence(HOLDS, Level.SUPPORTED,
                     {"n": [lo, self.pol.support], "all": True},
                     "critic")
        return self.witness_or(cid, "critic", w, e, rows)

    def census(self, cid):
        k, (lo, hi) = self.claims[cid], self.pol.census
        w, rows, of = self.p.census(k["c"], lo, hi)
        if of != k["text"]:
            return self.about(cid, "search.census", of)
        e = Evidence(HOLDS, Level.VALIDATED,
                     {"n": [lo, hi], "all": True}, "search.census")
        return self.witness_or(cid, "search.census", w, e, rows)

    def certify_census(self, cid):
        k, (lo, hi) = self.claims[cid], self.pol.census
        res = self.p.certify_census(k["c"], lo, hi)
        if res["claim"] != k["text"]:
            return self.about(cid, "verify.census", res["claim"])
        h = self.store.put(res)
        e = Evidence(HOLDS, Level.CERTIFIED,
                     {"n": [lo, hi], "all": res["complete"]},
                     "verify.census", "verify.coverage", h)
        if (res["complete"] and res["fails"] == 0
                and res["undecided"] == 0):
            return self.evidence(cid, e, actor="verify.census")
        out = {"actor": "verify.census", "artifact": h}
        if res["fails"]:  # the floating-point census missed one
            out["witness"] = res["first_fail"]
            out["withdraw"] = [x.row() for x in k["evidence"]
                               if x.verdict == HOLDS]
        if not res["complete"]:
            out |= self.evidence(cid, e, actor="verify.census")
        self.escalate("disagreement", cid, claimed=k["text"],
                      found="floating point: holds; certified: "
                      f"{res['fails']} fail, {res['undecided']} "
                      f"undecided, complete: {res['complete']}",
                      artifact=h)
        return out

    def search(self, cid):
        k, (lo, hi) = self.claims[cid], self.pol.search
        w, count, of = self.p.search(k["c"], lo, hi)
        if of != k["text"]:
            return self.about(cid, "search.beam", of)
        e = Evidence(HOLDS, Level.SURVIVED_SEARCH,
                     {"n": [lo, hi], "all": False,
                      "candidates": count}, "search.beam")
        return self.witness_or(cid, "search.beam", w, e, count)

    def certify_witness(self, cid):
        k = self.claims[cid]
        cert = self.p.certificate(k["c"], k["witness"])
        h = self.store.put(cert)
        try:
            verdict, values = self.p.check(cert)
        except ValueError as err:
            verdict, values = f"invalid: {err}", {}
        out = {"cert": h, "checked": verdict, "values": values}
        if verdict == FAILS:
            e = Evidence(FAILS, Level.CERTIFIED,
                         {"witness": k["witness"],
                          "n": self.p.size(k["witness"])},
                         "verify.producer", "verify.checker", h)
            return out | self.evidence(cid, e, actor="verify")
        self.escalate("disagreement", cid, claimed=k["text"],
                      found=f"floating point: fails; checker: "
                      f"{verdict}", certificate=h)
        wrong = [x.row() for x in k["evidence"]
                 if x.verdict == FAILS]
        return out | {"actor": "verify", "disputed": True,
                      "withdraw": wrong}

    def formal(self, cid):
        k = self.claims[cid]
        res = self.lean(k["c"], self.store.get(k["cert"]), cid)
        if "status" not in res:
            return {"actor": "formal.lean",
                    "result": res["unsupported"]}
        h = self.store.put(res)
        out = {"actor": "formal.lean", "result": res["status"],
               "artifact": h}
        if res["status"] != "checked":
            self.escalate("disagreement", cid, claimed=k["text"],
                          found="certified refutation, but Lean "
                          f"reports {res['status']}", artifact=h)
            return out
        t = res["template"]
        e = Evidence(FAILS, Level.FORMALLY_VERIFIED,
                     {"witness": k["witness"],
                      "n": self.p.size(k["witness"])},
                     "formal.lean", f"template:{t[:12]}", h)
        if not self.pol.needs_human(5, t, self.approved):
            return out | self.evidence(cid, e, actor="formal.lean")
        if self.pol.autonomy < 3:
            self.escalate("statement", cid, claimed=k["text"],
                          statement=res["statement"], artifact=h)
        elif not any(c["kind"] == "template"
                     and c["facts"]["template"] == t
                     for c in self.cards):
            self.escalate("template", None, template=t,
                          example_claim=k["text"],
                          example_statement=res["statement"])
        return out | {"pending": [e.row()]}

    # -- rounds, stopping, people ------------------------------
    def escalate(self, kind, cid, **facts):
        self.do("escalate", "orchestrator", cid,
                card=card(kind, len(self.cards) + 1, cid, **facts))

    def finish(self, r):
        new = [k for k in self.claims.values() if k["round"] == r
               and status(k["evidence"])[0] == HOLDS
               and not k["disputed"]]
        self.do("round", "orchestrator", round=r, new=len(new))
        patience = self.pol.patience
        reason = None
        if r >= self.pol.rounds:
            reason = "round budget"
        elif (len(self.history) >= patience
              and not any(self.history[-patience:])):
            reason = f"no new survivor in {patience} rounds"
        elif self.tokens >= self.pol.tokens:
            reason = "token budget"
        if reason:
            alive = {k["id"]: f"{k['text']}  [{scope(k)}]"
                     for k in self.claims.values()
                     if status(k["evidence"])[0] == HOLDS
                     and not k["disputed"]}
            if alive:
                self.escalate("survivors", None, claims=alive)
            self.do("stop", "orchestrator", reason=reason)

    def decide(self, card_id, decision, by):
        """Record a person's decision on a card."""
        k = next(c for c in self.cards if c["id"] == card_id)
        f = k["facts"]
        pending = [e for c in self.claims.values()
                   for e in c["pending"]]
        tag = f"template:{f.get('template', '')[:12]}"
        records = {
            "statement": [e.row() for e in pending
                          if e.artifact == f.get("artifact")],
            "promotion": [f.get("record")],
            "template": [e.row() for e in pending
                         if e.checked_by == tag],
        }.get(k["kind"], [])
        extra = {"records": records}
        if k["kind"] == "template":
            extra["template"] = f["template"]
        if k["kind"] == "library":
            extra |= {"ref": f["result"], "artifact": f["artifact"]}
        self.do("decide", f"human:{by}", k["claim"], card=card_id,
                kind=k["kind"], decision=decision, **extra)

    def feedback(self):
        return [(k["text"], *status(k["evidence"]),
                 k["witness"] and self.p.size(k["witness"]))
                for k in self.claims.values()]

    def table(self):
        rows = []
        for k in self.claims.values():
            verdict, level = status(k["evidence"])
            rows.append({"id": k["id"], "claim": k["text"],
                         "source": k["source"],
                         "verdict": ("disputed" if k["disputed"]
                                     else verdict),
                         "level": int(level), "scope": scope(k),
                         "pending": len(k["pending"]),
                         "tags": k["tags"]})
        return rows


def _ev(row):
    return Evidence(row["verdict"], Level(row["level"]),
                    row["scope"], row["by"], row["checked_by"],
                    row["artifact"])


def scope(k):
    """The strongest evidence for the verdict, in a few words."""
    verdict, _ = status(k["evidence"])
    parts = []
    for e in sorted(k["evidence"], key=lambda e: -e.level):
        if verdict in (HOLDS, "refuted") and e.verdict != (
                HOLDS if verdict == HOLDS else FAILS):
            continue
        s = e.scope
        if "ref" in s:
            text = s["ref"]
        elif "witness" in s:
            text = f"counterexample of size {s['n']}"
        else:
            text = (f"n = {s['n'][0]}..{s['n'][1]}"
                    + ("" if s.get("all") else ", searched"))
        parts.append(f"{e.level.name.lower()}: {text}")
    return "; ".join(dict.fromkeys(parts))
