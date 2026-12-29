# The large run, 2026-12-29

Both jobs ran from a clone of the repository at commit `1a28cbd`
(2026-12-29 10:03 +0100), which added `predictions/predictions.json`
with SHA-256 `910b832e...`; see `registration.txt`.

- `ch12-check` (job 183458, 37 minutes on one node with 128 cores,
  AMD EPYC 9554): `build.txt`, `check.txt`, `murmur.txt`, `env.txt`,
  `tests.txt`.
- `ch12-detective` (job 183459, one RTX PRO 6000 Blackwell, vLLM
  0.33.0, gpt-oss-120b): `detective.jsonl` with all 96 answers,
  `grade.txt` as the grader printed it on the cluster,
  `nvidia-smi.txt`, `vllm-version.txt`, `tests-detective.txt`.

`grade-fixed.txt` was computed afterwards from the same
`detective.jsonl`, with no new model calls:

    python -m detective.grade runs/2026-12-29-cluster/detective.jsonl

Two changes separate it from `grade.txt`. The parser now ignores
markdown and unusual dashes, so that `**THEOREM:** none.` is read as
a THEOREM line (8 answers); `tests/test_detective.py` tests it. And
the list of accepted names for the card `bad` gained five entries
after we read its answers (`epsilon`, `factoris`, `factoriz`,
`product formula`, `dokchitser`); with the old list, that card has 12
right answers instead of 15. The log of the vLLM server is not kept
here. Home directories in the logs read `/home/user`.
