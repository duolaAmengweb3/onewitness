# Reproduce the handoff

From this folder run `python3 verify.py` with assertions enabled (tested with Python 3.14). It reruns the model-selected keys against SQLite, checks expected outcomes, links all 44 readbacks, and regenerates report.md. No network or model needed. The receipts are consistency evidence, not independent signatures.

For a new experiment use a disposable checkout, a dedicated local Meko store (tested with 1.20261215.0), and an authenticated subscription Codex CLI. This consumes model quota. Point MEKO_HOME to the store and MEKO_URL to its loopback MCP endpoint. Move the four JSON archives and report.md out of the disposable relay folder first. Run in order:

1. `python3 run.py` publishes a synthetic rule and uses fresh ephemeral, read-only CLI sessions with user config ignored. It records the actual prompt, CLI usage including context overhead, elapsed milliseconds, choice, retrieved source and SQL result. CLI default model, exact backend snapshot unavailable. No tools allowed in the decision response. If no double payment occurs, the incident-dependent correction has no example and stops. Preserve that result. The public walkthrough illustrates this archived run only.
2. `python3 compare.py` toggles a local approval pointer between two already published versions. A frozen copy, a SQL reader and a Meko reader queue before the switch and read again after it. The Meko reader searches for the approved ID and verifies the artifact. The registry supplies the reference. This tests version delivery, not top-hit quality. All three use Meko for logging.
3. `python3 resume.py` tests recovery from the old queued Meko reference. It injects an unavailable lookup by skipping the read, or withdraws approval after reading. It retries the final write twice in total.
4. `python3 readback.py` retrieves messages in a separate MCP connection. `python3 verify.py` checks the archive. Its expected counts describe the published sample. Model choices may differ.

The message IDs, timestamps and conversation outputs are from Meko. The tool inputs, search rank, model response, latency and ledger outcomes are application observations saved in those messages. This is an application trace, not a complete native portal export. No human timing results or live payments. A hold leaves work outstanding.
