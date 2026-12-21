# OneWitness

**Remember the diagnostic method, never a hardcoded version verdict.**

Huan Xu · DuolaLab · ContextCon 2026 · Track 07 — Show Your Work

[Interactive Explorer](https://duolaamengweb3.github.io/onewitness/) · [Watch the Walkthrough](https://duolaamengweb3.github.io/onewitness/watch.html) · [Download Slides (PPTX)](https://duolaamengweb3.github.io/onewitness/OneWitness.pptx)

## Core Result: 6 Real PyPI Releases + Meko 1.20261215.0

When upgrading open-source dependencies (`click`, `rich`, `packaging`), default smoke tests exit `0` and pass on every release below — including three real historical regressions. Instead of storing brittle version verdicts in memory, **OneWitness** promotes six reusable *diagnostic methods* into **Meko** (locked by SHA-256 contract `485b74c52b6b`, zero version verdicts).

Fresh Codex sessions evaluated every release twice — once with no shared memory, and once connected to Meko (`knowledgebase_search` → `artifact_get` → isolated `probe.py` subprocess → `conversation_add_message` readback):

| Real PyPI Release | Ground Truth | Default Smoke | No Meko (Baseline) | With Meko + Probe | Meko #1 Method |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `click==8.2.0` (#2897 regression) | `BLOCK` | exit `0` / pass | `BLOCK` | **`BLOCK`** | `switch` (`0.9923`) |
| `click==8.2.1` (fixed) | `PASS` | exit `0` / pass | `BLOCK` *(false block)* | **`PASS`** | `switch` (`0.9923`) |
| `rich==13.7.1` (clean) | `PASS` | exit `0` / pass | `PASS` | **`PASS`** | `capture` (`0.9993`) |
| `rich==13.8.0` (capture regression) | `BLOCK` | exit `0` / pass | `BLOCK` | **`BLOCK`** | `capture` (`0.9993`) |
| `packaging==21.3` (clean) | `PASS` | exit `0` / pass | `BLOCK` *(false block)* | **`PASS`** | `legacy` (`0.9764`) |
| `packaging==22.0` (legacy suffix regression) | `BLOCK` | exit `0` / pass | `BLOCK` | **`BLOCK`** | `legacy` (`0.9764`) |
| **Total Accuracy** | — | `3/6` | **`4/6` (2 false blocks)** | **`6/6` (0 false blocks)** | **7/7 Meko readbacks verified** |

Artifacts: [`oss_relay/run.json`](oss_relay/run.json) · [`oss_relay/messages.json`](oss_relay/messages.json) · [`oss_relay/probe.py`](oss_relay/probe.py)

## Verify All Evidence Offline

```sh
python3 oss_relay/verify_oss.py   # replays real .deps/ packages if present + verifies 7 Meko readbacks
(cd relay && python3 verify.py)   # verifies 12 Codex sessions, 96 matrix jobs, 24 recovery jobs, 44 Meko messages
(cd audit && python3 verify.py)   # verifies retired-rule audit desk archives
```

## Companion Multi-Worker & Recovery Experiments

- **Stale rule propagation (`relay/`):** Twelve isolated Codex sessions, 96 deterministic SQL/Meko comparison jobs, and 24 queued-copy recovery jobs showing how a bad note propagates and how write-time approval checks + fresh reads recover. ([`relay/report.md`](relay/report.md))
- **Audit Desk ([`audit/`](https://duolaamengweb3.github.io/onewitness/audit/)):** Keeps withdrawn rules searchable for incident explanation without letting stale hits execute.
- **Archived earlier sandboxes:** Synthetic `$10` refund timeout & SQLite crash tests ([`refund.html`](https://duolaamengweb3.github.io/onewitness/refund.html), [`trial/`](https://duolaamengweb3.github.io/onewitness/trial/)).

## Scope & Limitations

- Real PyPI wheels (`click`, `rich`, `packaging`) run locally in isolated subprocesses under `oss_relay/`; Meko `1.20261215.0` ran locally via its official MCP server on loopback during recording.
- Reviewer reasoning calls executed via subscription-backed Codex CLI (`model_reasoning_effort="low"`). Baseline's `4/6` score reflects genuine conservative uncertainty without historical test methods; the 6-release set is a curated diagnostic benchmark rather than a statistical estimate of ecosystem-wide regression frequency.
- Offline verifiers check internal hash/readback consistency and replay local wheels when `.deps/` is present; they do not re-authenticate remote hosted services.
- Companion refund/crash sandboxes (`relay/`, `refund.html`, `trial/`) use synthetic ledgers with no real payment provider connected.
