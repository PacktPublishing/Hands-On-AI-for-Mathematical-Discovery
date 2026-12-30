"""Generators. Each round a generator returns its raw output (a
prompt and a reply, or a list), which the orchestrator stores, and
the claims are read from that raw output, so that a replay of the
stored output yields exactly the same claims."""


class Recorded:
    """Proposals that exist already: mined bounds, the replies of
    a model in Chapter 7, conjectures from the literature."""

    def __init__(self, proposals):
        self.proposals = proposals  # [(text, source), ...]

    def ask(self, rnd, feedback):
        items = self.proposals if rnd == 1 else []
        return {"items": items}, 0

    def read(self, raw):
        return [tuple(p) for p in raw["items"]], []


class Replay:
    """The raw outputs of an earlier run, round by round."""

    def __init__(self, raws, reader):
        self.raws, self.reader = raws, reader

    def ask(self, rnd, feedback):
        raw = self.raws.get(rnd)
        if raw is None:
            return {"items": []}, 0
        return raw, raw.get("tokens", 0)

    def read(self, raw):
        return self.reader.read(raw)


class Model:
    """A language model behind an OpenAI-compatible server, asked
    once per round, with what the system has learned so far."""

    def __init__(self, complete, prompt, reader, seed=0):
        self.complete, self.prompt = complete, prompt
        self.reader, self.seed = reader, seed

    def ask(self, rnd, feedback):
        text = self.prompt(feedback)
        reply, tokens = self.complete(
            [{"role": "user", "content": text}], self.seed + rnd)
        return {"prompt": text, "reply": reply,
                "tokens": tokens}, tokens

    def read(self, raw):
        return self.reader.read(raw)


class BoundReader:
    """Claims 'lambda1^2 >= f' from a reply in the JSON format of
    Chapter 7. A second, cruder count of the bounds in the reply
    tells the orchestrator when the reader lost some."""

    def __init__(self, bounds, source):
        self.bounds, self.source = bounds, source

    def read(self, raw):
        out = [tuple(p) for p in raw.get("items", [])]
        alerts = []
        replies = raw.get("replies", []) + (
            [raw["reply"]] if "reply" in raw else [])
        for reply in replies:
            try:
                fs = self.bounds(reply)
            except (ValueError, KeyError, TypeError,
                    AttributeError):
                fs = []
            crude = reply.count('"f"')
            if crude > len(fs):
                alerts.append(f"the reader kept {len(fs)} of "
                              f"{crude} bounds in a reply")
            out += [(f"lambda1^2 >= {f}", self.source) for f in fs]
        return out, alerts


def load_raws(store, ledger_entries):
    """Round -> raw output, from the ledger of an earlier run."""
    return {e["out"]["round"]: store.get(e["out"]["raw"])
            for e in ledger_entries if e["step"] == "generate"}

