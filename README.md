# OneWitness

**When an AI reviewer says “tests confirm”, which tests actually ran?**

[Inspect the evidence](https://duolaamengweb3.github.io/onewitness/) · [Watch the walkthrough](https://duolaamengweb3.github.io/onewitness/watch.html) · [Read the generated audit](AUDIT.md) · [Slides](OneWitness.pptx)

Huan Xu, DuolaLab. ContextCon, Theme 07, Show Your Work.

In a second Meko Cloud WorkbenchLM conversation, a reviewer recalled a correction about a custom Click flag. It then claimed a different switch had passed tests. We had not supplied that program or its results. [Read both prompts and excerpts](evidence/cloud.json). A single exchange illustrates the risk. It cannot establish how common the error is or whether memory caused it.

I built a harmless [follow-up program](publish.py). The switch only prints a boolean. With the switch present, Click 8.2.0 printed false and 8.2.1 printed true. Both exited 0. The earlier lesson was useful for choosing a test. Neither version could vouch for the other.

## Inspect a decision in under two minutes

Open the interactive replay. Choose Click 8.2.0. Copy the basic report ten times, then withdraw the only observation of the switch. The release needs review. Restore the observation, choose 8.2.1, then open the trace. Compare with Rich 13.8.0. Download the audit for exact values, methods, artifact hashes and Meko message IDs. The public website uses recorded results. The local server can run fresh checks without exposing an API key.

## What ran

Three deterministic Python roles in separate MCP sessions use the official [Meko local release](https://github.com/yugabyte/meko/releases/tag/meko-v1.20261215.0). The introductory cloud chats are a separate case. The scripted release checks do not call a language model.

1. A librarian adds six authored methods and promotes them to shared memory. The observer stores a basic test as a Meko artifact and records its hash in a conversation.
2. A fresh tester reads the artifact, checks package and version, and searches the shared knowledge base. Only exact matches to the approved source IDs and method texts qualify. A retrieved method must fit the package contract before it can run. Stored text never becomes executable code.
3. The reviewer reads the test artifact back, checks its parent, and records PASS, BLOCK or REVIEW. An unavailable service stops the batch. The validation input runs after the decision. For the first observation we interrupted the process and resumed from a checkpoint. This tests that specific boundary, not arbitrary crash recovery.
4. The audit reconstructs decisions from messages. The online verifier also reads back 90 messages and 60 artifacts against the original local Meko store. Hash checks detect accidental mismatches. They do not authenticate a maliciously rewritten archive.

## Findings and limits

All 30 basic checks passed. The follow-ups found 12 mismatches, confirmed by a second input per version. The 12 initial versions and 18 additional versions cover only three behavior families. Cases were chosen around known changes. They do not estimate the failure rate of software releases. The 18-version extension used the same probes. We added a distutils compatibility shim to load packaging 20.9 on Python 3.12. We had seen outcomes during environment checks. This was not blind testing.

|Consumer requirement|Versions failing / checked|Test and cross-check|
|---|---:|---|
|[Click #2897](https://github.com/pallets/click/issues/2897)|1 / 10|Read a custom --help callback, then combine short flags. The separate --publish follow-up agrees across the ten versions.|
|[Rich #3540](https://github.com/Textualize/rich/issues/3540)|6 / 10|Export captured output to text, then HTML.|
|[packaging #681](https://github.com/pypa/packaging/issues/681)|5 / 10|Read historical pytz constraints with year-letter suffixes. Stricter parsing can be intentional. This is a downstream compatibility requirement.|

Running every known test directly reached the same outcomes. For these fixed packages, use that simpler baseline when auditability and discovery do not matter. In a separate [wording test](evidence/stress.json), Meko selected the intended method 20/24 times versus 13/24 for a basic BM25 implementation. Both returned candidates for all six unrelated questions. The approval gate requires a supported contract. These 24 queries are paraphrases written by the builder, not independent incidents. No user adoption, cost savings or general model accuracy claim is implied.

## Reproduce

Use Python 3.12, uv, a POSIX shell and a clean checkout on macOS or Linux. The scripts fetch pinned wheels from PyPI, including the yanked Click 8.2.2 solely for historical compatibility testing. Keep them isolated from real applications. No GPU is required.

```sh
sh prepare.sh
sh compat.sh
shasum -c evidence/frozen.sha256
python3.12 test_graph.py
python3.12 verify.py
python3.12 serve.py
# Visit http://127.0.0.1:8741/ and choose Run locally.
```

For a new Meko experiment, work in a disposable copy because these commands replace recorded results. Start an isolated local Meko instance per its official documentation. Point MEKO_HOME to its data directory containing client.token, and set MEKO_URL to the loopback MCP endpoint. Use a fresh store so unrelated memories cannot crowd out the test corpus. The published run used port 17777. The cloud MCP option via MEKO_API_KEY and MEKO_DATAPACK_ID is untested. No cloud credentials are needed for the local path.

```sh
export MEKO_HOME=/path/to/your/isolated/meko/data
export MEKO_URL=http://127.0.0.1:17777/mcp
python3.12 audit.py --interrupt
python3.12 audit.py --resume
python3.12 extend.py
python3.12 stress.py
python3.12 verify.py --online
python3.12 report.py
python3.12 build.py
```

Run the online verifier against the same Meko store as the experiment. Recorded IDs are references, not credentials. The model chat and the original media are fixed exhibits. Review narrative counts before publishing a different run. The audio uses synthesized narration. AI assistance was used for research, implementation and editorial review.
