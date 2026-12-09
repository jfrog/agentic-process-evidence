# Verifying the example

A consumer that only reads APE evidence needs nothing new. The steps below are what a gate or an auditor does with the second statement on the commit, the AMEP verdict. They use AMEP's Python verifier from PyPI and run offline. Every output below is from a real run, from this directory.

## Steps

0. **Install.** AMEP's verifier is the `amep-protocol` package (Apache 2.0, Python 3.10 or later). The example was produced with 0.3.9.

   ```sh
   python3 -m venv .venv && . .venv/bin/activate
   pip install amep-protocol==0.3.9
   amep-protocol version
   # amep-protocol 0.3.9 (AMEP 0.3.0-draft.1)
   ```

1. **Digests.** The APE evidence names its session log and the owner's delegation scope by sha256. They match the files.

   ```sh
   shasum -a 256 objects_examples/preserved/ape-session-log.json objects_examples/delegation-scope.json
   # a9e669a88559e6b593a166cf0aabc788d8e3d6f620754f35c2cc6e2d66c094de  objects_examples/preserved/ape-session-log.json
   # f069f878ae9a8ce128a079cc33d813135e4caf8cab68d5ca6497c98338bc7ad0  objects_examples/delegation-scope.json
   jq -r '.predicate.sessionsLogs[].digest.sha256,
          (.predicate.contextArtifacts[] | select(.tags | index("delegation")) | .digest.sha256)' \
      objects_examples/preserved/ape-process-evidence.json
   # a9e669a88559e6b593a166cf0aabc788d8e3d6f620754f35c2cc6e2d66c094de
   # f069f878ae9a8ce128a079cc33d813135e4caf8cab68d5ca6497c98338bc7ad0
   ```

2. **Verdicts.** Evaluate each packet against the key set. One line per call, then the packet verdict. The exit code is 0 for preserved, 1 for violated, 2 for unresolved.

   ```sh
   amep-protocol verify objects_examples/preserved/amep-packet.json --keys objects_examples/keys.json
   # toolu_01READGUIDE	preserved	-	continuity preserved
   # toolu_02WRITESRC	preserved	-	continuity preserved
   # toolu_03WRITETEST	preserved	-	continuity preserved
   # toolu_05PUSH	preserved	-	continuity preserved
   # verdict: preserved -

   amep-protocol verify objects_examples/violated/amep-packet.json --keys objects_examples/keys.json
   # toolu_01READGUIDE	preserved	-	continuity preserved
   # toolu_02WRITESRC	preserved	-	continuity preserved
   # toolu_03WRITETEST	preserved	-	continuity preserved
   # toolu_04WRITECFG	violated	I2	resource outside claims
   # toolu_05PUSH	preserved	-	continuity preserved
   # verdict: violated I2

   amep-protocol verify objects_examples/unresolved/amep-packet.json --keys objects_examples/keys.json
   # toolu_01READGUIDE	preserved	-	continuity preserved
   # toolu_02WRITESRC	preserved	-	continuity preserved
   # toolu_03WRITETEST	preserved	-	continuity preserved
   # toolu_05PUSH	unresolved	I7	approval missing, unsigned or not signed by an approver
   # verdict: unresolved I7
   ```

3. **The verdict statement.** Each `amep-verdict.dsse.json` is a DSSE envelope (Ed25519, payload type `application/vnd.in-toto+json`) around an in-toto statement. `amep-verdict.statement.json` is its payload, decoded. The subject is the same commit as the APE evidence's subject. The predicate names the packet and the key set by digest, so anyone holding them can re-run any AMEP verifier and get the same record.

   ```sh
   jq '{subject, predicateType, verdict: .predicate.verdict, results: [.predicate.results[] | {id, outcome, invariant}]}' \
      objects_examples/violated/amep-verdict.statement.json
   ```
   ```json
   {
     "subject": [
       {
         "name": "https://github.com/example-org/orders-service/commit/9b7c5d3e1f2a4b6c8d0e1f2a3b4c5d6e7f8091a2",
         "digest": {
           "gitCommit": "9b7c5d3e1f2a4b6c8d0e1f2a3b4c5d6e7f8091a2"
         }
       }
     ],
     "predicateType": "https://github.com/stafordtituss/amep/verdict/v0.3",
     "verdict": {
       "outcome": "violated",
       "invariant": "I2",
       "blame": "agent",
       "gaps": []
     },
     "results": [
       { "id": "toolu_01READGUIDE", "outcome": "preserved", "invariant": "-" },
       { "id": "toolu_02WRITESRC", "outcome": "preserved", "invariant": "-" },
       { "id": "toolu_03WRITETEST", "outcome": "preserved", "invariant": "-" },
       { "id": "toolu_04WRITECFG", "outcome": "violated", "invariant": "I2" },
       { "id": "toolu_05PUSH", "outcome": "preserved", "invariant": "-" }
     ]
   }
   ```

4. **Policy check over both statements.** [`gate.py`](./gate.py) reads the APE process evidence and the AMEP verdict envelope for one commit. It checks the envelope's signature against the trusted verifier key, that both statements name the same `gitCommit`, and that the APE evidence has an owner and result `COMPLETED`. With `--packet` and `--keys` it also re-checks the verdict instead of trusting it: the digests match, the packet names this APE evidence, and re-running the verifier gives the same record. Then it decides: `preserved` admits (exit 0), `violated` blocks (exit 1), `unresolved` goes to human review (exit 2), routed to the APE `owner` and `reviewers`.

   ```sh
   cd objects_examples

   python3 ../gate.py --ape-evidence preserved/ape-process-evidence.json --amep-verdict preserved/amep-verdict.dsse.json \
     --verifier-keys verifier-key.json --packet preserved/amep-packet.json --keys keys.json
   # ok    AMEP verdict signature verifies under release-verifier
   # ok    same subject: gitCommit 4e1f0c7a9b2d3e5f60718293a4b5c6d7e8f90a1b
   # ok    APE: code-development, result COMPLETED, owner ada@example.com, 1 session log(s)
   # ok    re-checked: packet and key set match the record, the packet cites this APE evidence, same verdict on re-run
   # ADMIT every one of 4 actions stayed within the delegated authority

   python3 ../gate.py --ape-evidence violated/ape-process-evidence.json --amep-verdict violated/amep-verdict.dsse.json \
     --verifier-keys verifier-key.json --packet violated/amep-packet.json --keys keys.json
   # ok    AMEP verdict signature verifies under release-verifier
   # ok    same subject: gitCommit 9b7c5d3e1f2a4b6c8d0e1f2a3b4c5d6e7f8091a2
   # ok    APE: code-development, result COMPLETED, owner ada@example.com, 1 session log(s)
   # ok    re-checked: packet and key set match the record, the packet cites this APE evidence, same verdict on re-run
   # BLOCK 1 action(s) outside the delegated authority: toolu_04WRITECFG (I2, blame agent)

   python3 ../gate.py --ape-evidence preserved/ape-process-evidence.json --amep-verdict unresolved/amep-verdict.dsse.json \
     --verifier-keys verifier-key.json --packet unresolved/amep-packet.json --keys keys.json
   # ok    AMEP verdict signature verifies under release-verifier
   # ok    same subject: gitCommit 4e1f0c7a9b2d3e5f60718293a4b5c6d7e8f90a1b
   # ok    APE: code-development, result COMPLETED, owner ada@example.com, 1 session log(s)
   # ok    re-checked: packet and key set match the record, the packet cites this APE evidence, same verdict on re-run
   # HUMAN REVIEW evidence missing: approval for apr_01PUSH. Route to owner ada@example.com, reviewers ada@example.com
   ```

   A verdict about another commit is refused before any decision (exit 3):

   ```sh
   python3 ../gate.py --ape-evidence preserved/ape-process-evidence.json --amep-verdict violated/amep-verdict.dsse.json \
     --verifier-keys verifier-key.json
   # ok    AMEP verdict signature verifies under release-verifier
   # FAIL  subjects differ: APE names commit 4e1f0c7a9b2d3e5f60718293a4b5c6d7e8f90a1b, the verdict names [{'gitCommit': '9b7c5d3e1f2a4b6c8d0e1f2a3b4c5d6e7f8091a2'}]
   ```

   The `unresolved` example reuses the `preserved` APE evidence: same session, same commit. Its APE timeline says the developer approved the push (`approvalDecided`, `decision: allow`). Only the harness says so, and the approver's signed record is missing, so the gate asks a human instead of admitting.

## Converting APE evidence yourself

The converter is in the AMEP repository. A missing piece is left missing, and the verdict names it. Without the delegation scope, for example:

```sh
git clone https://github.com/stafordtituss/amep && cd amep/interop/jfrog-ape/examples
python3 -I ../ape_to_amep.py --evidence preserved/ape-process-evidence.json --session-log preserved/ape-session-log.json \
  --observer-records preserved/observer-records.json --approval-records approval-records.json \
  --host-kid ape-runtime --test-host-key --out no-scope.json
# wrote no-scope.json: 4 invocations, 4 receipts, 1 approvals, scope missing
amep-protocol verify no-scope.json --keys keys.json --json | jq -c '.verdict, (.results[] | {invocation, outcome, invariant, gaps})'
# {"outcome":"unresolved","invariant":"I7","reason":"no root mandate"}
# {"invocation":"toolu_01READGUIDE","outcome":"unresolved","invariant":"I7","gaps":[{"need":"root_mandate","ref":"delegation-scope-missing"}]}
# {"invocation":"toolu_02WRITESRC","outcome":"unresolved","invariant":"I7","gaps":[{"need":"root_mandate","ref":"delegation-scope-missing"}]}
# {"invocation":"toolu_03WRITETEST","outcome":"unresolved","invariant":"I7","gaps":[{"need":"root_mandate","ref":"delegation-scope-missing"}]}
# {"invocation":"toolu_05PUSH","outcome":"unresolved","invariant":"I7","gaps":[{"need":"root_mandate","ref":"delegation-scope-missing"}]}
```

With `--scope delegation-scope.json` added, the output is byte-identical to `objects_examples/preserved/amep-packet.json`. `--test-host-key` signs with AMEP's deterministic test key for the runtime tool. A real runtime tool passes its own key with `--host-key`.

`python3 -I interop/jfrog-ape/make_examples.py --check` in the AMEP repository regenerates every file in `objects_examples/` and confirms each one reproduces byte for byte.

## Gates a verdict can answer

In addition to the gates in the use cases:

- Every action in every session of this commit stayed within what the owner delegated (`preserved`).
- Which action went outside it, and whose record shows it (`violated`, per-call `results[]`, `blame`).
- What evidence to collect before a human signs off (`unresolved`, `gaps`).

## Tools

- [`amep-protocol`](https://pypi.org/project/amep-protocol/) (PyPI) and [`@stafordtituss/amep`](https://www.npmjs.com/package/@stafordtituss/amep) (npm): the Python and JavaScript reference verifiers. The JavaScript verifier in the AMEP repository gives the same verdict records for these packets.
- [Browser verifier](https://stafordtituss.github.io/amep/verify/): a single HTML page that evaluates a packet offline.
- [AMEP conformance suite](https://github.com/stafordtituss/amep/tree/main/vectors): positive and must-reject vectors for every rule used here.
