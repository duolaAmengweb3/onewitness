# OneWitness

**A $10 refund timed out twice. How much did the customer get?**

Huan Xu · DuolaLab · ContextCon · Track 07 — Show Your Work

[Try all four cases](https://duolaamengweb3.github.io/onewitness/) · [Watch the walkthrough](https://duolaamengweb3.github.io/onewitness/watch.html) · [Download the slides](https://duolaamengweb3.github.io/onewitness/OneWitness.pptx)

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
