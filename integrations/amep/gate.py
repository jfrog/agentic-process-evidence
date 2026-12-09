"""Release-gate check over two statements on one commit: APE process evidence and a signed AMEP verdict.

  python3 gate.py --ape-evidence APE.json --amep-verdict VERDICT.dsse.json --verifier-keys VERIFIER-KEY.json \
                  [--packet PACKET.json --keys KEYS.json]

1. The AMEP verdict envelope verifies under a trusted verifier key (DSSE, Ed25519).
2. Both statements name the same commit: the APE subject's gitCommit is among the verdict's subjects.
3. The APE evidence has an owner and result COMPLETED.
4. With --packet and --keys, the verdict is re-checked rather than trusted: the packet and key set digests match the
   record, the packet names this APE evidence by digest, and re-running the verifier gives the same record.
5. Decision: preserved -> ADMIT (exit 0); violated -> BLOCK (exit 1); unresolved -> HUMAN REVIEW (exit 2), naming the
   missing evidence and the APE owner and reviewers to route it to. A failed check above is exit 3.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import sys

from amep_protocol.core import canon, evaluate_text
from amep_protocol.verdicts import PREDICATE_TYPE, statement, verify_envelope

APE_PREDICATE = "https://jfrog.com/evidence/agentic-process/v0.1"


def fail(msg: str) -> int:
    print(f"FAIL  {msg}")
    return 3


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--ape-evidence", required=True)
    ap.add_argument("--amep-verdict", required=True)
    ap.add_argument("--verifier-keys", required=True, help="JSON object {keyid: Ed25519 public key hex}")
    ap.add_argument("--packet")
    ap.add_argument("--keys")
    a = ap.parse_args(argv)

    ape_bytes = open(a.ape_evidence, "rb").read()
    ape = json.loads(ape_bytes)
    try:
        st = verify_envelope(json.load(open(a.amep_verdict)), json.load(open(a.verifier_keys)))
    except ValueError as e:
        return fail(f"AMEP verdict envelope: {e}")
    print("ok    AMEP verdict signature verifies under", ", ".join(s["keyid"] for s in json.load(open(a.amep_verdict))["signatures"]))
    if st.get("predicateType") != PREDICATE_TYPE or ape.get("predicateType") != APE_PREDICATE:
        return fail("unexpected predicate types")

    commit = ape["subject"][0]["digest"].get("gitCommit")
    if commit not in [s["digest"].get("gitCommit") for s in st["subject"]]:
        return fail(f"subjects differ: APE names commit {commit}, the verdict names {[s['digest'] for s in st['subject']]}")
    print(f"ok    same subject: gitCommit {commit}")

    p = ape["predicate"]
    if not p.get("owner") or p.get("result") != "COMPLETED":
        return fail("APE evidence needs an owner and result COMPLETED")
    print(f"ok    APE: {p['processType']}, result {p['result']}, owner {p['owner']}, {len(p.get('sessionsLogs', []))} session log(s)")

    rec = st["predicate"]
    if a.packet and a.keys:
        data, keys = open(a.packet, "rb").read(), json.load(open(a.keys))
        if hashlib.sha256(data).hexdigest() != rec["packet"]["sha256"]:
            return fail("packet digest does not match the verdict record")
        if hashlib.sha256(canon(keys)).hexdigest() != rec["keyset"]["sha256"]:
            return fail("key set digest does not match the verdict record")
        link = json.loads(data).get("x-ape", {})
        if link.get("processEvidence", {}).get("sha256") != hashlib.sha256(ape_bytes).hexdigest():
            return fail("the packet was not derived from this APE evidence")
        again = statement(data, keys, evaluate_text(data.decode(), keys), rec.get("verifier"), subjects=st["subject"])
        if again["predicate"] != rec:
            return fail("re-running the verifier gives a different record")
        print("ok    re-checked: packet and key set match the record, the packet cites this APE evidence, same verdict on re-run")

    v = rec["verdict"]
    if v["outcome"] == "preserved":
        print(f"ADMIT every one of {len(rec['results'])} actions stayed within the delegated authority")
        return 0
    if v["outcome"] == "violated":
        bad = [r for r in rec["results"] if r["outcome"] == "violated"]
        print(f"BLOCK {len(bad)} action(s) outside the delegated authority: "
              + "; ".join(f"{r['id']} ({r['invariant']}, blame {r['blame']})" for r in bad))
        return 1
    gaps = [f"{g['need']} for {g['ref']}" for r in rec["results"] for g in r["gaps"]]
    print(f"HUMAN REVIEW evidence missing: {'; '.join(gaps)}. Route to owner {p['owner']}"
          + (f", reviewers {', '.join(p['reviewers'])}" if p.get("reviewers") else ""))
    return 2


if __name__ == "__main__":
    sys.exit(main())
