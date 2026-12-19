# The missing receipts

OneWitness · Huan Xu · DuolaLab · [Try the two-minute case](https://duolaamengweb3.github.io/onewitness/trial/)

Two attempts used different keys. Both callers observed a missing reply, represented as a timeout. We forced a separate Python process to exit before or after each SQLite commit. The resulting balances were $0, $10, $10 and $20 for a single $10 obligation. These are exhaustive binary schedules in a toy model, not likelihoods.

| Strategy | Correct final totals across four schedules |
|---|---:|
| Assume the work is finished | 2 |
| Send a new key after the incident | 1 |
| Reverse one credit | 1 |
| Retry the first attempt key | 2 |
| Check final postings and reconcile atomically | 4 |
| Use a stable key from the start and retry it | 4 |

An observer seeing only the same two timeouts cannot determine which of three net adjustments to apply. The test assumes one isolated refund, no further in-flight writes, an authoritative local ledger and one transactional writer at a time. If finality cannot be verified, hold for review. In real systems a provider, delayed events and reversal permissions matter. No payment API or real accounts are involved.

Prefer stable keys from the outset. The exercise concerns handoffs after that protection was missed. For every schedule we also interrupted correction just before or after commit, then started two separate recovery processes. All eight reruns ended at $10. These are controlled restarts. Process scheduling does not guarantee simultaneous execution.

## Reproduce

Run python3 experiment.py in this folder with Python 3.11 or newer. It reruns the child processes in temporary directories, checks the recorded results and prints totals. Run python3 build.py to check artifact links and rebuild the static page.

The three scripted roles separately recorded a withdrawal decision, a hold, a ledger observation and a settlement check per case. The first operator records the block, the settlement worker holds, the observer records the ledger and the worker reconciles. Meko transports the incident and evidence between roles. SQLite provides finality and enforces the adjustment. The withdrawn permission is a scenario input here. The page replays evidence, and receipt prefixes are identifiers, not public attestations. Optional record.py requires a dedicated local Meko instance on 127.0.0.1 port 17777 with MEKO_HOME and loopback MEKO_URL configured. Run it in a disposable repository copy to capture fresh sandbox conversations.

## Reader test

The clock begins on opening a case and stops after the third response. The exercise tests willingness to wait for evidence, the amount implied by the ledger, and the difference between retrieval and authorization. A correct attempt is three correct choices within 120 seconds. It does not measure free-form explanations. First attempts are self-reported, not independently verified. Reloading resets the flag. The page includes no analytics. Hosting infrastructure may log ordinary web requests. Posting a result to GitHub is optional and public. Do not include personal or financial information.
