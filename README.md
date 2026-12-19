# OneWitness

**Who taught four workers to pay twice?**

Huan Xu · DuolaLab · ContextCon · Track 07 — Show Your Work

[Trace a payment](https://duolaamengweb3.github.io/onewitness/) · [Watch the walkthrough](https://duolaamengweb3.github.io/onewitness/watch.html) · [Download the slides](https://duolaamengweb3.github.io/onewitness/OneWitness.pptx)

One customer requested $10. The case ID stayed the same across two messages. The delivery ID changed. Which field should a worker count?

I gave four pairs of messages to Codex in twelve separate sessions. Without a team note, all four workers waited. A dispatcher shared a mistaken rule through Meko. All four new workers chose delivery and wrote $20 each to separate test ledgers. A reviewer linked a correction to the first failed payment. Four new workers chose case and paid $10 each.

[Open the two-minute draw](https://duolaamengweb3.github.io/onewitness/) to explain a payment. [Change the timing](https://duolaamengweb3.github.io/onewitness/#lab) to test a queued copy in a browser simulation. The site uses recorded calls and runs the simulator locally. No account or payment required.

**What changed my mind.** Checking permission caught stale work, but it stalled legitimate single payments too. In 96 deterministic jobs, fresh SQL and Meko readers tied when given the same approved reference. Both failed on queued copies without a final check. In 24 follow-up jobs, a fresh Meko read and another check let eight pay once. A missing read or another withdrawal held the other sixteen.

Meko stores the original memory, promoted knowledge, rule artifact and handoff conversations. The local registry selects the approved source. SQLite checks permission inside the write transaction. The dispatcher and reviewer are scripted. Codex chose among three actions. These four pairs vary identifiers and option order, with a fixed sequence of conditions. They demonstrate how a supplied rule can change a decision in this setup. They cannot estimate how often a model would invent or spread one in production.

[Generated report](relay/report.md) · [44 Meko message readbacks](relay/messages.json) · [Prompts, choices and receipts](relay/run.json) · [Reproduction](relay/README.md)

```sh
(cd relay && python3 verify.py)
```

## Earlier experiment / [What if the receipt never arrives?](https://duolaamengweb3.github.io/onewitness/refund.html)

Two attempts used different keys. Neither returned a receipt. In four controlled runs, we stopped each process just before or after its database commit. The caller saw the same two timeouts every time.

| First attempt committed | Second attempt committed | Customer received | Adjustment to reach $10 |
|---|---|---:|---:|
| No | No | $0 | +$10 |
| Yes | No | $10 | $0 |
| No | Yes | $10 | $0 |
| Yes | Yes | $20 | −$10 |

These four cases cover every combination in this model. They tell us nothing about how often each occurs.

[Generated audit report](audit/report.md) · [Decision receipts](audit/audit.json) · [Crash test records](trial/results.json)

## Follow the handoff

In the [timed challenge](https://duolaamengweb3.github.io/onewitness/trial/), decide what to do before you see the ledger. Then check the balance and decide which rule the worker may use.

Three scripted roles share the incident and evidence through Meko. An operator records a block, a worker waits, and an observer reports the final postings. The worker reconciles the difference in a SQLite transaction. If the postings are still uncertain, the worker should keep waiting.

A stable request key from the start worked in all four cases. Once two keys had already been used, retrying the first key worked in only two. Checking final postings and reconciling worked in all four. We interrupted the correction on either side of commit, then started two recovery processes. All eight reruns ended at $10.

## Can a retired rule still turn up first?

[Explore the separate decision audit](https://duolaamengweb3.github.io/onewitness/audit/). Follow refund-0 from a double credit back to the shared rule and forward to the balancing entry. Meko keeps the history searchable. The local executor checks permission in SQLite.

Across refunds, migrations and exports, the audit found nine failures in 18 synthetic jobs. The recovery worker repaired all nine and left the other nine alone. On 12 fresh jobs, replaying the first search hits from a separate recording produced two failures. The approved revisions and a local copy with the same fixes each produced zero.

## Reproduce locally

From the repository root, use Python 3.14 with default assertion settings.

```sh
python3 trial/experiment.py
(cd audit && python3 verify.py)
```

The first command reruns the process interruptions in temporary directories. The second checks the archived evidence offline. It cannot authenticate the service. See the [trial notes](trial/README.md) and [audit notes](audit/README.md) for fresh Meko runs.

The site replays recorded evidence. The refund model assumes one isolated obligation, final local postings and one writer at a time. All data is synthetic. No payment provider is connected. The audit uses scripted processes and human-authored fixes. Local withdrawal applies only to this executor.

[Earlier CLI work](https://github.com/duolaAmengweb3/onewitness/tree/8a484aa)
