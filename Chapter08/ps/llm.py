"""Many completions at once from an OpenAI-compatible server such as
vLLM. The server batches concurrent requests on the GPU, so the
client simply sends them from a pool of threads."""

import json
import urllib.request
from concurrent.futures import ThreadPoolExecutor


def ask(base_url, model, text, params):
    body = {"model": model, **params,
            "messages": [{"role": "user", "content": text}]}
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as r:
        out = json.loads(r.read())
    usage = out.get("usage") or {}
    return (out["choices"][0]["message"].get("content") or "",
            usage.get("completion_tokens", 0))


def client(base_url, model, params, workers=32):
    """A function that maps a list of prompts to a list of (reply,
    tokens) pairs; a failed request gives ('', 0)."""
    def one(item):
        text, seed = item
        try:
            return ask(base_url, model, text,
                       {**params, "seed": seed})
        except Exception:
            return "", 0

    def complete(prompts, seeds):
        with ThreadPoolExecutor(workers) as pool:
            return list(pool.map(one, zip(prompts, seeds)))
    return complete
