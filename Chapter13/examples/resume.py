"""Kill a run in the middle with SIGKILL, start it again, and
compare its last hash with that of a run that was not killed.
Usage: python examples/resume.py ROOT REFERENCE_ROOT LINES"""

import json
import signal
import subprocess
import sys
import time

from common import HERE

root, ref, lines = HERE / sys.argv[1], HERE / sys.argv[2], \
    int(sys.argv[3])
cmd = [sys.executable, str(HERE / "examples" / "bench.py"),
       sys.argv[1]]
ledger = root / "ledger.jsonl"
p = subprocess.Popen(cmd, cwd=HERE, stdout=subprocess.DEVNULL)
while not ledger.exists() or \
        len(ledger.read_text().splitlines()) < lines:
    time.sleep(0.05)
p.send_signal(signal.SIGKILL)
p.wait()
text = ledger.read_text()
cut = json.loads(text.splitlines()[-1]) if text.strip() else {}
print(f"killed after {len(text.splitlines())} lines, last step: "
      f"{cut.get('step')} {cut.get('claim')}")
subprocess.run(cmd, cwd=HERE, check=True, stdout=subprocess.DEVNULL)
last = [json.loads(s)["hash"] for s in
        (root / "ledger.jsonl").read_text().splitlines()][-1]
want = [json.loads(s)["hash"] for s in
        (ref / "ledger.jsonl").read_text().splitlines()][-1]
print(f"resumed: last hash {last[:16]}\nreference:    hash "
      f"{want[:16]}, " + ("equal" if last == want else "DIFFERENT"))
