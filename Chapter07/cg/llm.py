"""Conjectures from a language model, read as data: the reply must
contain one JSON object, every bound in it must parse in the grammar
of cg.expr, and nothing in the reply is ever executed."""

import json
import urllib.request

PROMPT = """\
For every pair (n, mu) with 3 <= n <= 16, the table gives the
smallest value of lambda1^2 over all trees with n vertices and
matching number mu. Here lambda1 is the largest eigenvalue of the
adjacency matrix.

n,mu,min_lambda1_squared
{rows}

Propose up to 10 lower bounds lambda1^2 >= f(n, mu) that you
believe hold for every tree, as tight as possible. Write f with
the names n and mu, numbers, + - * / ^, sqrt and parentheses only.
Answer with one JSON object and nothing else:
{{"bounds": [{{"f": "...", "why": "..."}}]}}"""


def prompt(pairs):
    """pairs: (n, mu, smallest lambda1^2) for every pair."""
    rows = "\n".join(f"{n},{mu},{t:.6f}" for n, mu, t in pairs)
    return PROMPT.format(rows=rows)


def ask(base_url, model, text, seed, params):
    """One chat completion from an OpenAI-compatible server such as
    vLLM; returns the reply text and the raw response."""
    body = {"model": model, "seed": seed, **params,
            "messages": [{"role": "user", "content": text}]}
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=1800) as r:
        out = json.loads(r.read())
    return out["choices"][0]["message"].get("content") or "", out


def bounds(reply):
    """The strings f of a reply: the JSON object from the first '{'
    to the last '}'. Any other shape raises an exception."""
    start, end = reply.find("{"), reply.rfind("}")
    data = json.loads(reply[start:end + 1])
    return [str(b["f"]) for b in data["bounds"]]
