"""Offline zero-network verifier for OneWitness OSS Meko shared-memory archive."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def main() -> None:
    run = json.loads((HERE / "run.json").read_text())
    msgs = json.loads((HERE / "messages.json").read_text())
    rows = run["rows"]
    assert len(rows) == 6, len(rows)
    assert len(msgs) == 7, len(msgs)  # 1 publish + 6 release audits

    msg_by_id = {m["message_id"]: m for m in msgs}
    assert run["pub_receipt"]["message_id"] in msg_by_id
    assert msg_by_id[run["pub_receipt"]["message_id"]]["output"] == run["pub_receipt"]["output"]

    # Re-run real smoke + targeted probe + oracle offline if .deps/ exists
    has_deps = (ROOT / ".deps").exists()
    for r in rows:
        rec = r["meko_receipt"]
        assert rec["message_id"] in msg_by_id
        assert msg_by_id[rec["message_id"]]["output"] == rec["output"]
        assert r["smoke"]["exit"] == 0 and r["smoke"]["passed"] is True
        assert r["meko"]["cited_memory_id"] in run["memory_ids"]
        assert r["meko"]["decision"] in ("PASS", "BLOCK")
        assert r["baseline"]["decision"] in ("PASS", "BLOCK")
        if has_deps:
            dep = ROOT / ".deps" / f"{r['package']}-{r['version']}"
            env = {**os.environ, "PYTHONPATH": str(dep), "PYTHONNOUSERSITE": "1"}
            for kind, expected in (("smoke", r["smoke"]["observed"]), (r["expected_probe"], r["meko"]["extra"]["observed"]), ("oracle", r["oracle"]["observed"])):
                if r["meko"]["chosen_probe"] != r["expected_probe"] and kind == r["expected_probe"]:
                    continue
                out = subprocess.check_output([sys.executable, "-S", str(HERE / "probe.py"), r["package"], r["version"], kind], env=env, text=True, timeout=10)
                assert json.loads(out) == expected, (r["package"], r["version"], kind, out, expected)
        print(
            f"  {r['package']:9s} {r['version']:6s} | truth={r['ground_truth']:5s} | "
            f"base={r['baseline']['decision']:5s} | meko={r['meko']['decision']:5s} (probe={r['meko']['chosen_probe']})"
        )

    s = run["summary"]
    assert s["meko_correct"] == sum(r["meko"]["correct"] for r in rows)
    assert s["baseline_correct"] == sum(r["baseline"]["correct"] for r in rows)
    print(f"OK: {len(rows)} real OSS releases & {len(msgs)} Meko message readbacks verified (deps_replayed={has_deps}).")
    print(f"    baseline={s['baseline_correct']}/{s['total_releases']} (bad caught {s['baseline_regressions_caught']}/{s['regressions']}) | meko={s['meko_correct']}/{s['total_releases']} (bad caught {s['meko_regressions_caught']}/{s['regressions']})")


if __name__ == "__main__":
    main()
