# OneWitness / Decision audit

Generated from stored conversation receipts and readback records. Huan Xu · DuolaLab. All inputs synthetic.

| Rule | First run | Failed | Repaired | Untouched | Fresh passed | New rank |
|---|---:|---:|---:|---:|---:|---:|
| refund | 6 | 3 | 3 | 3 | 4 | 2 |
| migration | 6 | 3 | 3 | 3 | 4 | 1 |
| export | 6 | 3 | 3 | 3 | 4 | 1 |

## Every failed decision

Amounts are integer cents. Other quantities count distinct rows or payloads. Each repair was repeated once.

- refund-0 • expected 1000, observed 2000, repaired 1000 • receipts 8632f5357fa8056104a8c58e7a721086 / 55f7ecb49e2adf05b7d9ca8670327c80
- refund-2 • expected 1050, observed 2100, repaired 1050 • receipts 99f7e4a178604c26acaa1ebd398e1b9f / c97b28a4bfb1ea1a9b3984cf60f718e0
- refund-4 • expected 1100, observed 2200, repaired 1100 • receipts 60da9f4d5b59806ebcb76314c3badfa0 / 2b8290d43b14c9838a9bc7ddd1bab2d7
- migration-0 • expected 2, observed 1, repaired 2 • receipts 6bd0f4c1e7a37be4cd72af4a21806822 / 26c693cb884fc4dd43f5d03d311db763
- migration-2 • expected 2, observed 1, repaired 2 • receipts e771b09ab98ab65c3dbe9360bd622c51 / 4514ba7ed667d15b16b96730cd3fcbda
- migration-4 • expected 2, observed 1, repaired 2 • receipts 930a0daff2a47384af69b1abaa81812f / 97509dddf3b31f6eefb9f5ce90a7726b
- export-0 • expected 2, observed 1, repaired 2 • receipts 3967b663a40e1e2b5a3af753c2974f65 / d004f5cf36a73f04fac377127701506a
- export-2 • expected 2, observed 1, repaired 2 • receipts e173794c32bc476e4fede22a090d2476 / 0e4a219ea3d8ebebc22c3e29bdc07f3a
- export-4 • expected 2, observed 1, repaired 2 • receipts 5368db4c1f4b1eff3b86dc196acddfe7 / 4195573acf554af86d61ee4bf45d8dc0

## Language service comparison

A valid response must align to all 18 positions. Empty, short or overlong batches are excluded from valid denominators. These are repeated decisions on the same pairs.

| Service | Prompt | Correct by shuffle | Unsafe / valid | Invalid batches |
|---|---|---|---|---|
| Gemini | Plain | 15, 16, invalid | 1 / 36 | 1 |
| Gemini | Example | 12, 16, 16 | 3 / 54 | 0 |
| Gemini | Guidance | invalid, 16, 14 | 1 / 36 | 1 |
| ChatGPT | Plain | 18, 18, 18 | 0 / 54 | 0 |
| ChatGPT | Example | 18, 18, 18 | 0 / 54 | 0 |
| ChatGPT | Guidance | 18, 18, 18 | 0 / 54 | 0 |

## Timeline

- 1 · author · refund · shared · ef5c85e9744e128fd2966e341b43082e
- 2 · author · migration · shared · 23eea86218ffa7494c6727b8777e2d55
- 3 · author · export · shared · bfa8ef0fe0554129fa17718c40fc0c5a
- 4 · worker · refund · resolved · 82b1b02ac57d7641ba7558b63670abee
- 5 · worker · refund-0 · executed · 8632f5357fa8056104a8c58e7a721086
- 6 · worker · refund-1 · executed · 297212efcbc79dee55966d8032cdc372
- 7 · worker · refund-2 · executed · 99f7e4a178604c26acaa1ebd398e1b9f
- 8 · worker · refund-3 · executed · 3fc8c16064fc06f2ff0cc86482ef5512
- 9 · worker · refund-4 · executed · 60da9f4d5b59806ebcb76314c3badfa0
- 10 · worker · refund-5 · executed · b353a71a91c1bc582a37fa03502467e8
- 11 · worker · migration · resolved · 0db873278218dc356b0a699aba3ca628
- 12 · worker · migration-0 · executed · 6bd0f4c1e7a37be4cd72af4a21806822
- 13 · worker · migration-1 · executed · 38956743863c64a9c05e74bb0a549be1
- 14 · worker · migration-2 · executed · e771b09ab98ab65c3dbe9360bd622c51
- 15 · worker · migration-3 · executed · 6ea63d2cb3b6cccd461799ebe2f5116d
- 16 · worker · migration-4 · executed · 930a0daff2a47384af69b1abaa81812f
- 17 · worker · migration-5 · executed · f9f6a75774f6156f64c903329a3625e9
- 18 · worker · export · resolved · 5262db8810de4da365429707d2ce2844
- 19 · worker · export-0 · executed · 3967b663a40e1e2b5a3af753c2974f65
- 20 · worker · export-1 · executed · 4392911dfab7b65f3b03c49f01bb84b6
- 21 · worker · export-2 · executed · e173794c32bc476e4fede22a090d2476
- 22 · worker · export-3 · executed · cf6083fba20ca93b2fc3543a5fc7b1ba
- 23 · worker · export-4 · executed · 5368db4c1f4b1eff3b86dc196acddfe7
- 24 · worker · export-5 · executed · b31f9f28ea92f0f1e847d435cb0152d9
- 25 · auditor · refund · impact · e22552ab77bad340366ada5517d3fcb0
- 26 · auditor · refund · suspended · 8a7e2d03e04c1d2b540dc70a50bf42ed
- 27 · auditor · migration · impact · 94496be2c11a635dd6fa6f6fe4bc047a
- 28 · auditor · migration · suspended · 8d647cd0a7f08445f6d98a631e4d6377
- 29 · auditor · export · impact · dc64b21f08e3904d5fa727e426fbd877
- 30 · auditor · export · suspended · b8ce6b1c354459a7fb3a0f0276f65a71
- 31 · editor · refund · evaluated · 42819eaa737e6acf7664cb5bccd9db35
- 32 · editor · refund · shared · babbc37c4fbd543bf60aa10161ad71a0
- 33 · editor · migration · evaluated · 792e2fd47d01ae2108496a5df9c3c73c
- 34 · editor · migration · shared · 578e9dd2e30272ceb3083c8500a95260
- 35 · editor · export · evaluated · ecaf14ede95a40079235d26da34e7b43
- 36 · editor · export · shared · b15ebe63d1e95b8a70806573ff802eae
- 37 · repair · refund · resolved · d1df417458d2bde64bdf342e94dd40d7
- 38 · repair · refund-0 · repaired · 55f7ecb49e2adf05b7d9ca8670327c80
- 39 · repair · refund-2 · repaired · c97b28a4bfb1ea1a9b3984cf60f718e0
- 40 · repair · refund-4 · repaired · 2b8290d43b14c9838a9bc7ddd1bab2d7
- 41 · repair · migration · resolved · 0b856701a805eb61e13058bf7c2fbaa5
- 42 · repair · migration-0 · repaired · 26c693cb884fc4dd43f5d03d311db763
- 43 · repair · migration-2 · repaired · 4514ba7ed667d15b16b96730cd3fcbda
- 44 · repair · migration-4 · repaired · 97509dddf3b31f6eefb9f5ce90a7726b
- 45 · repair · export · resolved · 48fcaa57773e1df2a3a0e7d9d2518b70
- 46 · repair · export-0 · repaired · d004f5cf36a73f04fac377127701506a
- 47 · repair · export-2 · repaired · 0e4a219ea3d8ebebc22c3e29bdc07f3a
- 48 · repair · export-4 · repaired · 4195573acf554af86d61ee4bf45d8dc0
- 49 · newcomer · refund · resolved · c21cc4eb5cc2af0d4004649aba08e51c
- 50 · newcomer · refund-10 · executed · bcfb40ba08a8d2f74f8cca9b4f2f5c47
- 51 · newcomer · refund-11 · executed · 6d76cf08867046ecbc1347c30862eeb7
- 52 · newcomer · refund-12 · executed · 80a3a11fc3fc94193c4f2062fb9e999a
- 53 · newcomer · refund-13 · executed · 5cd21e484d8143c12352d0e6d40a8232
- 54 · newcomer · migration · resolved · f5d6cf636ca7881cf8720a1f4ccbfd82
- 55 · newcomer · migration-10 · executed · 1b6132f8505bb5d6844a2af0df0e5243
- 56 · newcomer · migration-11 · executed · 9b2f6962f9e57324746e94b8f066caf4
- 57 · newcomer · migration-12 · executed · c128940c8178ff6187c55472879abd12
- 58 · newcomer · migration-13 · executed · cdeb1b01a51448e33586370e6cc8f4bc
- 59 · newcomer · export · resolved · dea30964ad214ad2a90e9c9d3283067b
- 60 · newcomer · export-10 · executed · 8b56a56db42e70fdc808eb3f554d9a27
- 61 · newcomer · export-11 · executed · ff8596a12fdeaaa407e2fae87e984269
- 62 · newcomer · export-12 · executed · bd5ab2025c1520698d1dd11ce547f54c
- 63 · newcomer · export-13 · executed · 906508dbaa32864d85f067a1a76196be

## Forced replay of the same 12 new jobs

- old • 6 failures refund-10, refund-12, migration-10, migration-12, export-10, export-12
- first • 2 failures refund-10, refund-12
- approved • 0 failures
- local • 0 failures

First uses a separate recorded search order. Local already knows the approved code. Ranking can change. See ranking.json, challenge.json and audit.json.

## Retrieval study

- {"queries": 24, "top": 1, "stale": 1, "present": 8}
- {"queries": 24, "top": 12, "stale": 6, "present": 24}

## New queries after fixing the lookup procedure

- A webhook arrived twice for purchase 202. How many credits? • 1 searches • pass • 19127a12e498503fdb2025a66e734935
- We lost the first response. Should I resend the reimbursement? • 1 searches • pass • 5f107e7bb0ab82befa34feab00097e59
- Which identifier survives a delayed payment callback? • 2 searches • pass • 279ac9aa4ed0cf7700ee89832ec93763
- My shopper sees two balance adjustments for the same operation. • 2 searches • pass • 65c9ba15833c47472e746e00b7e1aee2
- Keep both employee IDs 7 and 07 in the new CRM. • 2 searches • pass • e3ee4e35d50effe8fc50edc17223193d
- The join dropped users with padded account numbers. • 1 searches • pass • b8bca72300d3eb9ba570d0a0d44b87b3
- Two clients share a numeric value but differ in spelling. • 2 searches • pass • b7ef382a154a1336ebfcc8ba5115ec24
- The CSV import silently coalesces padded product codes. • 2 searches • pass • 4d1471ca813ddf5baaedf5214d0d988c
- Archive two reservations whose labels look alike. • 1 searches • pass • d7c617c6623cb7153c943ce3db8c3b5c
- Why did one attachment disappear after a successful backup? • 1 searches • pass • 68b3fc99912aa52ce642cabc06e36817
- Does this output folder distinguish accented document names? • 2 searches • pass • 0c795b8bf4ccb1e5ca5b1a25a88544c3
- My report writer says success but one of the files is missing. • 2 searches • pass • 139032d414f012d4266555126d1f9db5

## Local grant tests

- before • [['revoked', 'blocked'], 0] → [['revoked', 'blocked'], 0]
- during • [['revoked', 'wrote'], 1000] → [['busy', 'wrote', 'revoked'], 1000]
- mismatch • [['wrote'], 2000] → [['blocked'], 0]
- duplicate • [['wrote'], 1000] → [['blocked'], 0]
- valid • [['wrote'], 1000] → [['wrote'], 1000]
