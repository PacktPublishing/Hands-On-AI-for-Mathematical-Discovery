"""One completion from an OpenAI-compatible server such as vLLM."""

import json
import urllib.request


def client(base_url, model, params, seconds=1800):
    """A function from a prompt and a seed to (reply, tokens). A
    failed request gives ('', 0)."""
    def complete(prompt, seed):
        body = {"model": model, **params, "seed": seed,
                "messages": [{"role": "user", "content": prompt}]}
        req = urllib.request.Request(
            base_url.rstrip("/") + "/chat/completions",
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=seconds) as r:
                out = json.loads(r.read())
        except OSError:
            return "", 0
        text = out["choices"][0]["message"].get("content") or ""
        return text, (out.get("usage") or {}).get(
            "completion_tokens", 0)
    return complete
