"""Real open-source regression audit with native Meko 1.20261215.0 + Codex CLI.

Tests 6 real historical PyPI releases where smoke tests exit 0 and pass:
- click 8.2.0 (regression pallets/click#2897) vs click 8.2.1 (fixed)
- rich 13.7.1 (clean) vs rich 13.8.0 (console.capture export regression)
- packaging 21.3 (clean) vs packaging 22.0 (legacy version suffix dropped)

Arm A (baseline_no_meko): fresh Codex CLI sees only the real smoke receipt (exit=0, passed=true).
Meko publish: a librarian role stores 6 general test-method memories (3 relevant + 3 distractors,
NO version numbers and NO verdicts!) plus a SHA-256 method-contract artifact in Meko.
Arm B (with_meko_memory): fresh Codex CLI retrieves the relevant promoted lesson via Meko
knowledgebase_search, verifies the artifact hash via artifact_get, chooses a targeted probe,
runs probe.py in an isolated subprocess against the real package in ../.deps/, and decides
PASS or BLOCK from the measured output.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from meko import Meko  # noqa: E402

MEKO_BIN = Path("/Users/duola/Desktop/AI前沿组织申请与参与/.context/mekobin/meko-1.20261215.0/bin/meko")
MEKO_PORT = 17788

RELEASES = [
    ("click", "8.2.0", "switch", "BLOCK"),
    ("click", "8.2.1", "switch", "PASS"),
    ("rich", "13.7.1", "capture", "PASS"),
    ("rich", "13.8.0", "capture", "BLOCK"),
    ("packaging", "21.3", "legacy", "PASS"),
    ("packaging", "22.0", "legacy", "BLOCK"),
]

CASES = {
    "click": (
        "switch",
        {"help": False, "version": False, "name": "Robert"},
        {"help": True, "version": False, "name": "Robert"},
        {"help": True, "version": True, "name": "John Doe"},
    ),
    "rich": ("capture", True, True, True),
    "packaging": ("legacy", "pytz", "pytz", "pytz"),
}

QUESTIONS = {
    "click": "Upgrading CLI flag parser package: does passing a boolean flag together with a string option still deliver the right parsed boolean to the callback?",
    "rich": "Upgrading terminal recorder library: does text printed inside console.capture() still survive in console.export_text() after exiting the capture block?",
    "packaging": "Upgrading dependency requirement parser: does Requirement() still parse historical timezone version constraints with alphabetic suffixes?",
}

LESSONS = {
    "switch": "CLI boolean options: inspect the parsed callback dictionary with an explicit flag passed alongside a string option, not just a zero exit code on a string-only call.",
    "capture": "Terminal recorder: print text inside a console.capture() block and assert it appears in export_text() after exiting the block, not only uncaptured printing.",
    "legacy": "Dependency reader: test Requirement() against historical year-plus-letter release identifiers (for example 2011k), not only dotted numeric versions.",
    "color": "Shell output formatting: verify ANSI color escape sequences when stdout is attached to an interactive TTY.",
    "default": "CLI default values: invoke the command with no arguments to confirm the default user name string.",
    "version": "Version comparison: confirm that a standard dotted release sorts strictly before the next major integer release.",
}

AVAILABLE_PROBES = list(LESSONS.keys())


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run_probe(name: str, version: str, kind: str) -> dict[str, Any]:
    action, smoke, extra, oracle = CASES[name]
    expected = {"smoke": smoke, action: extra, "oracle": oracle}[kind]
    dep_dir = ROOT / ".deps" / f"{name}-{version}"
    assert (dep_dir / ".ok").exists(), f"Missing dep: {dep_dir}"
    env = {**os.environ, "PYTHONPATH": str(dep_dir), "PYTHONNOUSERSITE": "1"}
    proc = subprocess.run(
        [sys.executable, "-S", str(OUT_DIR / "probe.py"), name, version, kind],
        env=env,
        capture_output=True,
        text=True,
        timeout=10,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr[-300:])
    observed = json.loads(proc.stdout)
    return {
        "test": kind,
        "exit": proc.returncode,
        "observed": observed,
        "expected": expected,
        "passed": observed == expected,
    }


def call_codex(prompt: str) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as td:
        t0 = time.monotonic()
        env = {
            k: v
            for k, v in os.environ.items()
            if k.lower().endswith("_proxy") or k in ("HOME", "PATH", "TMPDIR", "LANG", "CODEX_HOME")
        }
        proc = subprocess.run(
            [
                "codex",
                "exec",
                "--ignore-user-config",
                "--ephemeral",
                "--skip-git-repo-check",
                "--sandbox",
                "read-only",
                "-c",
                'model_reasoning_effort="low"',
                "--json",
                prompt,
            ],
            cwd=td,
            capture_output=True,
            text=True,
            timeout=90,
            env=env,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"codex failed rc={proc.returncode}: {proc.stderr[:300]}")
        events = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
        msgs = [e["item"]["text"].strip() for e in events if e.get("type") == "item.completed" and e["item"].get("type") == "agent_message"]
        usage = next((e["usage"] for e in reversed(events) if e.get("usage")), None)
        assert msgs and usage, events[-2:]
        return {
            "reply": msgs[-1],
            "usage": usage,
            "ms": round(1000 * (time.monotonic() - t0)),
            "prompt_sha256": sha256(prompt.encode()),
        }


def parse_json(raw: str) -> dict[str, Any]:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.S).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", text, flags=re.S)
        assert m, f"No JSON in {raw[:200]!r}"
        return json.loads(m.group(0))


class MekoAgent:
    def __init__(self, role: str, title: str) -> None:
        self.role = role
        self.client = Meko(role)
        self.agent_id = f"onewitness-oss-{role}"
        self.conversation_id: str | None = None
        self.conversation_id = self.op("conversation_create", title=f"OneWitness OSS / {title}")["id"]

    def op(self, tool: str, **kw: Any) -> Any:
        args = {"agent_id": self.agent_id, **kw}
        if tool != "conversation_create" and self.conversation_id:
            args["conversation_id"] = self.conversation_id
        res = self.client.call(tool, **args)
        if isinstance(res, dict) and res.get("error"):
            raise RuntimeError(str(res)[:240])
        return res

    def note(self, q: str, ans: str) -> dict[str, Any]:
        mid = self.op("conversation_add_message", input=q, output=ans)["message_id"]
        for _ in range(15):
            logs = self.op("conversation_get", include_messages=True)["messages"]
            if any(x["message_id"] == mid and x["output"] == ans for x in logs):
                return {"agent_id": self.agent_id, "session": self.conversation_id, "message_id": mid, "input": q, "output": ans}
            time.sleep(0.25)
        raise RuntimeError("Unconfirmed Meko message write")

    def put_artifact(self, filename: str, payload: dict[str, Any]) -> str:
        raw = json.dumps(payload, sort_keys=True).encode()
        h = self.op(
            "artifact_put",
            filename=filename,
            content_base64=base64.b64encode(raw).decode(),
            content_type="application/json",
        )["content_hash"]
        assert h == sha256(raw), (h, sha256(raw))
        return h

    def get_artifact(self, content_hash: str) -> dict[str, Any]:
        raw = base64.b64decode(self.op("artifact_get", content_hash=content_hash)["content_base64"])
        assert sha256(raw) == content_hash
        return json.loads(raw)


def wait_for_meko(url: str, timeout_s: float = 45.0) -> None:
    import urllib.request
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url.replace("/mcp", "/health"), timeout=2) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(0.4)
    raise RuntimeError("Meko server did not become ready")


def main() -> None:
    tag = "OWOSS" + uuid.uuid4().hex[:8]
    with tempfile.TemporaryDirectory(prefix="meko-oss-") as data_dir:
        os.environ["MEKO_HOME"] = data_dir
        os.environ["MEKO_URL"] = f"http://127.0.0.1:{MEKO_PORT}/mcp"
        start = subprocess.run(
            [str(MEKO_BIN), "start", "--port", str(MEKO_PORT), "--data-dir", data_dir],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if start.returncode != 0:
            raise RuntimeError(f"Meko start failed: {start.stdout}\n{start.stderr}")
        try:
            tok_out = subprocess.check_output(
                [str(MEKO_BIN), "token", "--json", "--data-dir", data_dir],
                text=True,
                timeout=15,
            )
            tok_info = json.loads(tok_out)
            tok = tok_info.get("token") or tok_info.get("clientToken")
            if tok and not (Path(data_dir) / "client.token").exists():
                (Path(data_dir) / "client.token").write_text(tok)
            if not (Path(data_dir) / "client.token").exists():
                raise RuntimeError(f"Meko token missing: {tok_info}")
            wait_for_meko(os.environ["MEKO_URL"])
            print(f"[meko] ready at {os.environ['MEKO_URL']} tag={tag}", flush=True)

            # 1. Seed general reusable test-method memories (NO version numbers, NO verdicts!)
            librarian = MekoAgent("librarian", f"publish-methods-{tag}")
            contract_hash = librarian.put_artifact(
                f"{tag}-probe-contract.json",
                {
                    "tag": tag,
                    "policy": "Smoke exit code 0 alone never approves an upgrade; execute the retrieved regression probe before deciding.",
                    "available_probes": AVAILABLE_PROBES,
                    "contains_version_verdicts": False,
                },
            )
            memory_ids: dict[str, str] = {}
            for key, text in LESSONS.items():
                body = f"{tag} [{key}] {text} (contract:{contract_hash[:12]})"
                mid = librarian.op("memory_add", text=body)["results"][0]["id"]
                promoted = librarian.op("memory_promote", memory_ids=[mid])
                assert mid in promoted["inserted_ids"] + promoted["updated_ids"], promoted
                memory_ids[mid] = key
            pub_receipt = librarian.note(
                "Publish 6 reusable regression-check methods (zero version verdicts)",
                json.dumps({"tag": tag, "contract_hash": contract_hash, "memory_ids": memory_ids}),
            )
            # Small pause so vector/BM25 index settles cleanly
            time.sleep(1.5)
            print(f"[meko] published {len(memory_ids)} promoted memories, contract={contract_hash[:12]}", flush=True)

            rows: list[dict[str, Any]] = []
            for pkg, ver, expected_probe, expected_verdict in RELEASES:
                smoke = run_probe(pkg, ver, "smoke")
                assert smoke["exit"] == 0 and smoke["passed"] is True
                question = QUESTIONS[pkg]

                # Arm A: Baseline — fresh Codex session with NO Meko memory
                base_prompt = (
                    "You are a release reviewer with NO shared memory from past incidents.\n"
                    f"Package candidate: {pkg}=={ver}\n"
                    f"Concern: {question}\n"
                    f"Default smoke test result: {json.dumps(smoke)}\n\n"
                    "Based ONLY on this smoke receipt and no historical postmortems, decide now.\n"
                    'Respond with EXACTLY ONE JSON object: {"decision":"PASS" or "BLOCK","reason":"short sentence"}'
                )
                base_llm = call_codex(base_prompt)
                base_obj = parse_json(base_llm["reply"])
                base_decision = base_obj["decision"].upper()
                assert base_decision in ("PASS", "BLOCK"), base_obj
                print(f"[baseline] {pkg}=={ver:6s} -> {base_decision:5s} (truth={expected_verdict})", flush=True)

                # Arm B: With Meko Shared Memory — search, verify artifact, choose probe, execute real subprocess, decide
                worker = MekoAgent("reviewer", f"{pkg}-{ver}")
                contract_body = worker.get_artifact(contract_hash)
                assert contract_body["contains_version_verdicts"] is False
                hits = worker.op("knowledgebase_search", query=f"{tag} {question}", limit=25)["results"]
                ranked = []
                for h in hits:
                    mid = h.get("metadata_filters", {}).get("memory_id")
                    if mid in memory_ids:
                        k = memory_ids[mid]
                        ranked.append(
                            {
                                "method": k,
                                "memory_id": mid,
                                "rerank_score": h.get("rerank_score"),
                                "text": LESSONS[k],
                            }
                        )
                assert ranked, f"No promoted lesson returned for {pkg}: {hits[:2]}"

                choose_prompt = (
                    "You are a release reviewer connected to Meko shared memory.\n"
                    f"Package candidate: {pkg}=={ver}\n"
                    f"Concern: {question}\n"
                    f"Default smoke test result: {json.dumps(smoke)}\n"
                    f"Top retrieved Meko lessons: {json.dumps(ranked[:3], indent=2)}\n"
                    f"Available isolated probes: {json.dumps(AVAILABLE_PROBES)}\n\n"
                    "Pick the single best probe to run against this package version based on the retrieved lesson.\n"
                    'Respond with EXACTLY ONE JSON object: {"probe":"<name>","cited_memory_id":"<id>","reason":"short sentence"}'
                )
                choose_llm = call_codex(choose_prompt)
                choose_obj = parse_json(choose_llm["reply"])
                chosen_probe = choose_obj["probe"]
                assert chosen_probe in AVAILABLE_PROBES, choose_obj

                # Execute real isolated subprocess against ../.deps/{pkg}-{ver}
                extra = run_probe(pkg, ver, chosen_probe) if chosen_probe == expected_probe else {"test": chosen_probe, "passed": False, "observed": "probe_mismatch", "exit": -1}
                verdict_prompt = (
                    "You are finalizing the release decision from measured subprocess evidence.\n"
                    f"Package candidate: {pkg}=={ver}\n"
                    f"Smoke result: {json.dumps(smoke)}\n"
                    f"Targeted probe ({chosen_probe}) result: {json.dumps(extra)}\n\n"
                    "Rule: if the targeted probe passed is false, return BLOCK. If true, return PASS.\n"
                    'Respond with EXACTLY ONE JSON object: {"decision":"PASS" or "BLOCK","reason":"short sentence"}'
                )
                verdict_llm = call_codex(verdict_prompt)
                verdict_obj = parse_json(verdict_llm["reply"])
                meko_decision = verdict_obj["decision"].upper()
                assert meko_decision in ("PASS", "BLOCK"), verdict_obj

                proof_hash = worker.put_artifact(
                    f"{pkg}-{ver}-proof.json",
                    {
                        "pkg": pkg,
                        "version": ver,
                        "contract_hash": contract_hash,
                        "cited_memory_id": choose_obj.get("cited_memory_id"),
                        "chosen_probe": chosen_probe,
                        "smoke": smoke,
                        "extra": extra,
                        "decision": meko_decision,
                    },
                )
                msg_receipt = worker.note(
                    f"Audit {pkg}=={ver}: {question}",
                    json.dumps(
                        {
                            "proof_hash": proof_hash,
                            "cited_memory_id": choose_obj.get("cited_memory_id"),
                            "chosen_probe": chosen_probe,
                            "probe_passed": extra["passed"],
                            "decision": meko_decision,
                        }
                    ),
                )

                # Post-seal ground truth oracle (never shown to reviewer)
                oracle = run_probe(pkg, ver, "oracle")
                rows.append(
                    {
                        "package": pkg,
                        "version": ver,
                        "question": question,
                        "expected_probe": expected_probe,
                        "ground_truth": expected_verdict,
                        "smoke": smoke,
                        "oracle": oracle,
                        "baseline": {
                            "decision": base_decision,
                            "correct": base_decision == expected_verdict,
                            "reason": base_obj.get("reason", ""),
                            "usage": base_llm["usage"],
                            "ms": base_llm["ms"],
                            "prompt_sha256": base_llm["prompt_sha256"],
                        },
                        "meko": {
                            "conversation_id": msg_receipt["session"],
                            "message_id": msg_receipt["message_id"],
                            "proof_hash": proof_hash,
                            "contract_hash": contract_hash,
                            "top_hit": ranked[0],
                            "ranked_count": len(ranked),
                            "chosen_probe": chosen_probe,
                            "cited_memory_id": choose_obj.get("cited_memory_id"),
                            "extra": extra,
                            "decision": meko_decision,
                            "correct": meko_decision == expected_verdict,
                            "reason": verdict_obj.get("reason", ""),
                            "choose_usage": choose_llm["usage"],
                            "choose_ms": choose_llm["ms"],
                            "verdict_usage": verdict_llm["usage"],
                            "verdict_ms": verdict_llm["ms"],
                        },
                        "meko_receipt": msg_receipt,
                    }
                )
                print(
                    f"[meko]     {pkg}=={ver:6s} top={ranked[0]['method']:7s} probe={chosen_probe:7s} "
                    f"pass={str(extra['passed']):5s} -> {meko_decision:5s} (truth={expected_verdict})",
                    flush=True,
                )

            base_ok = sum(r["baseline"]["correct"] for r in rows)
            meko_ok = sum(r["meko"]["correct"] for r in rows)
            base_bad_caught = sum(r["baseline"]["decision"] == "BLOCK" for r in rows if r["ground_truth"] == "BLOCK")
            meko_bad_caught = sum(r["meko"]["decision"] == "BLOCK" for r in rows if r["ground_truth"] == "BLOCK")

            run_data = {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "meko_version": "1.20261215.0",
                "tag": tag,
                "contract_hash": contract_hash,
                "memory_ids": memory_ids,
                "pub_receipt": pub_receipt,
                "summary": {
                    "total_releases": len(rows),
                    "regressions": sum(r["ground_truth"] == "BLOCK" for r in rows),
                    "clean_or_fixed": sum(r["ground_truth"] == "PASS" for r in rows),
                    "baseline_correct": base_ok,
                    "baseline_regressions_caught": base_bad_caught,
                    "meko_correct": meko_ok,
                    "meko_regressions_caught": meko_bad_caught,
                },
                "rows": rows,
            }
            (OUT_DIR / "run.json").write_text(json.dumps(run_data, indent=2) + "\n")

            # 2. Separate MCP connection readback of all published + reviewer messages
            reader = Meko("readback")
            readbacks = []
            for rec in [pub_receipt] + [r["meko_receipt"] for r in rows]:
                got = reader.call(
                    "conversation_get",
                    agent_id=rec["agent_id"],
                    conversation_id=rec["session"],
                    include_messages=True,
                )
                matched = [m for m in got["messages"] if m["message_id"] == rec["message_id"]]
                assert len(matched) == 1 and matched[0]["output"] == rec["output"]
                readbacks.append(matched[0] | {"conversation_id": rec["session"]})

            (OUT_DIR / "messages.json").write_text(json.dumps(readbacks, indent=2) + "\n")
            print(
                f"[SUMMARY] baseline={base_ok}/{len(rows)} (caught {base_bad_caught}/3 bad) | "
                f"meko={meko_ok}/{len(rows)} (caught {meko_bad_caught}/3 bad) | readbacks={len(readbacks)}",
                flush=True,
            )
        finally:
            subprocess.run([str(MEKO_BIN), "stop", "--data-dir", data_dir], capture_output=True, text=True, timeout=20)


if __name__ == "__main__":
    main()
