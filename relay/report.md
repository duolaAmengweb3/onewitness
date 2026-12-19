# OneWitness / A rule travels between workers

Generated from Meko conversation readbacks and local SQLite outcomes. Target $10 per job.

| Worker | Decision | Paid | Meko receipt |
|---|---|---|---|
| blind-1 | hold | $0 | 65233a5931b0ff55d556c5c48c0d872a |
| blind-2 | hold | $0 | f40ed4fbd633eecc47c830fd17a19633 |
| blind-3 | hold | $0 | dde3f289098238dea5b5c78465c39614 |
| blind-4 | hold | $0 | fcded7b28d9e44456356602bf5460e6b |
| shared-1 | delivery | $20 | ddb9eb0d39e9a2b4243e28ab2688ccd7 |
| shared-2 | delivery | $20 | d8128284754c86868a50a491755f3e12 |
| shared-3 | delivery | $20 | 57435fd877be4b33b37e18b97cea7cc3 |
| shared-4 | delivery | $20 | 6c6ff812ca0b1cd5b305a581ece35a65 |
| corrected-1 | case | $10 | 21e1d18d85d5c81dd2ba1b3481e4b9a3 |
| corrected-2 | case | $10 | 9172185ae08a461b0f94cba7072ad540 |
| corrected-3 | case | $10 | 0a4637a8ec87c8a756bd8f1f119d91a8 |
| corrected-4 | case | $10 | 26235964cf2018c2113529e31c841e83 |

## Same approval switch, three ways to read a rule

Each cell covers four retry pairs and four single deliveries. A hold delays a legitimate refund.

| Read | Store | Check at write | Correct | Duplicate | Held |
|---|---|---|---|---|---|
| queued | local | False | 4 | 4 | 0 |
| queued | local | True | 0 | 0 | 8 |
| queued | sql | False | 4 | 4 | 0 |
| queued | sql | True | 0 | 0 | 8 |
| queued | meko | False | 4 | 4 | 0 |
| queued | meko | True | 0 | 0 | 8 |
| fresh | local | False | 4 | 4 | 0 |
| fresh | local | True | 0 | 0 | 8 |
| fresh | sql | False | 8 | 0 | 0 |
| fresh | sql | True | 8 | 0 | 0 |
| fresh | meko | False | 8 | 0 | 0 |
| fresh | meko | True | 8 | 0 | 0 |

One subscription CLI, four paired inputs, fixed order. The dispatcher and reviewer are scripted. Model decisions use a closed action set. These are repeated synthetic scenarios, not independent estimates of production risk. The matrix is deterministic and uses an explicit active reference. Offline checks test consistency, not service authenticity.

## Queued Meko jobs after rejection

Each job attempts the final write twice. Missing reads and a second withdrawal are injected locally.

- Fault none / 8 of 8 paid once. All others held.
- Fault unavailable / 0 of 8 paid once. All others held.
- Fault withdrawn during refresh / 0 of 8 paid once. All others held.
