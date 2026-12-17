# AMEP integration

## Links to the project

- AMEP, the Agentic Mandate Evidence Protocol: <https://github.com/stafordtituss/amep> (Apache 2.0; spec, IETF draft, conformance vectors)
- Reference verifiers: Python `amep-protocol` and JavaScript `@stafordtituss/amep`, both in that repository under `packages/`
- Version used here: AMEP 0.3 packets, checked with the `amep-protocol` 0.3.9 sources. The `mandate` member and session-log subjects are in stafordtituss/amep#215 and not yet in a published package, so run the gate from the repository until the next release.
- Reference gate, fixtures and how to run them: [`interop/jfrog-ape/release-gate/`](https://github.com/stafordtituss/amep/tree/main/interop/jfrog-ape/release-gate) in the AMEP repository. It also has the full worked use case (an allowed `npm run format` that rewrites a production file) and how an APE session log becomes an AMEP packet.

## What it is good for

### Problem statement

APE process evidence says **who and what** took part in producing an artifact: the agent, harness, model, tools, owner, reviewers and session timeline. AMEP adds a per-session check of whether what the agent actually **did** stayed within what the owner allowed it to do.

This matters most with commands. A coding agent is allowed to run `npm run format`. The harness's permission check passes, the timeline records one allowed call, and the APE evidence is complete and valid. But the formatter (`prettier --write .`) also rewrites `config/prod/limits.yaml`, a production file the owner never delegated. No pre-execution rule about commands can see that, because the command itself doesn't know which files it will touch.

### What AMEP adds to APE

- A verdict per session: **preserved**, **violated** (naming the call, the rule and the party at fault) or **unresolved** (naming the missing evidence). AMEP computes it from the owner's signed delegation scope, the calls in the APE session log, and receipts from an observer outside the agent of what each call actually changed. Anyone with the same inputs can re-run it.
- The verdict is an in-toto statement whose subject is the session log, like APE's session alignment evidence. It names the delegation scope it was judged against, so a session can be judged again when the scope changes, without touching the APE evidence.
- A release gate that combines the APE process evidence with the verdicts on its sessions.

### Usage flows

1. **Release gate.** Before an artifact is promoted, the gate reads the APE process evidence for it, finds the AMEP verdict for each session it lists in `sessionsLogs[]`, re-checks each verdict, and applies the receiver's policy, for example strict, with a human hold for unresolved verdicts, or scoped to production paths. See [`Gate/`](./Gate/).
2. **Audit after the fact.** An auditor holding the APE evidence, the AMEP packet and the key set re-runs any AMEP verifier and gets the same verdict record, byte for byte.
3. **Human review with a reason.** An unresolved verdict names exactly which evidence is missing (for example, no record of what one command wrote), and the APE `owner` and `reviewers` say who to route it to.

### Relevant regulations

- **EU AI Act**: Article 12 (record-keeping) and Article 14 (human oversight). The verdict is a record of whether each action stayed within delegated authority, and an `unresolved` verdict is a defined point where a human must decide.
- **NIST AI RMF** (GOVERN, MEASURE): evidence that an autonomous system acted within its assigned authority, checkable by a third party.
- **Software supply-chain controls** (for example SLSA and NIST SSDF): the verdict is an in-toto statement, so it is stored and checked with the same tooling as other in-toto attestations.

This integration produces evidence relevant to those requirements. It doesn't by itself make anyone compliant.

## How to integrate

### Prerequisites

- APE process evidence for the artifact, with at least one session log (`sessionsLogs[]`).
- The owner's **delegation scope**, signed by the owner, as an AMEP mandate, stored where the converter and the gate can fetch it. It is not referenced from the APE evidence. The verdict statement names the scope it was judged against by `uri` and `digest`.
- An **effect observer** outside the agent that records what each call changed and signs it: the dev container or sandbox host, a file-system watcher, the git server. Without it, a command's effects are unknown and the verdict is `unresolved`.
- Ed25519 keys for the owner, the observer and the verdict signer, published as an AMEP key set.
- An AMEP reference verifier (Python 3.10+ with `cryptography`, or Node.js).

### Touched elements

| Element | Touched | How |
|---|---|---|
| Runtime | No | The agent runtime tool is unchanged. What each call changed comes from an observer outside the agent, which is a prerequisite, not part of APE. |
| Logs | Read only | The calls in the APE session log (`preToolUse` events) are an input to the AMEP verdict. Nothing is added to the log. |
| Evidence | Yes | An in-toto statement per session, with the session log as its subject: the AMEP verdict, predicate type `https://github.com/stafordtituss/amep/verdict/v0.3`. See [`Evidence_Predicate/`](./Evidence_Predicate/). |
| Gates | Yes | A release gate over the process evidence and its sessions' verdicts. See [`Gate/`](./Gate/). |

### Technical integration: the points of integration

```
artifact (commit 9b7c5d3e…)
  └─ APE process evidence      predicateType https://jfrog.com/evidence/agentic-process/v0.1
       sessionsLogs[] ───────► session log (uri, sha256 af2a1b04…)
                                     ▲
                                     │ subject
  AMEP verdict statement       predicateType https://github.com/stafordtituss/amep/verdict/v0.3
       predicate.mandate ────► owner's signed delegation scope (uri, sha256), outside APE
       predicate.verdict, results[]

  converter + AMEP verifier, run after the APE evidence is persisted:
       calls from the session log + delegation scope + observer records ──► verdict statement

  release gate: for each sessionsLogs[] entry, one verdict under an accepted mandate,
                re-checked, then the receiver's policy
```

1. **Verdict statement.** After the APE process evidence is created and persisted, a separate converter builds an AMEP packet for each session from the session log, the owner's delegation scope and the observer's records. An AMEP verifier evaluates it and signs an in-toto statement whose subject is the session log and which names the delegation scope ([`Evidence_Predicate/`](./Evidence_Predicate/)).
2. **Gate.** The gate reads the APE process evidence on the artifact, finds the verdict for each of its session logs by digest, re-checks each verdict and applies the receiver's policy ([`Gate/`](./Gate/)).

### Recommended lifecycle

1. Before the session: the owner signs the delegation scope and stores it.
2. During the session: the runtime tool records the APE timeline as usual, and the observer records what each call changed.
3. After the APE process evidence is created and persisted: the converter computes the AMEP verdict for each session and stores the signed verdict statement with the session log as its subject.
4. At promotion: run the gate. Keep the packet and key set the verdict names with the evidence, so the verdict can be re-checked later.
5. When the owner's delegation scope changes: judge the session again against the new scope. That gives a new verdict statement on the same session log, naming the new scope. The gate uses the verdicts under the scopes it accepts.

## Integration contents

```
integrations/amep/
├── README.md
├── Evidence_Predicate/
│   ├── spec.md              the AMEP verdict statement, an attestation on one session log
│   ├── mapping.md           how the verdict statement relates to APE fields, and how it is bound to one session of one APE evidence
│   └── examples/
│       ├── example_1.json   verdict statement: preserved
│       ├── example_2.json   verdict statement: violated (npm run format wrote outside the delegated paths)
│       └── example_3.json   verdict statement: unresolved (no record of what npm run format wrote)
└── Gate/
    ├── spec.md              gate inputs, checks and how a receiver states its policy
    ├── mapping.md           what the gate reads from each attestation
    └── examples/
        ├── example_1.md     strict gate: violated → REJECT
        ├── example_2.md     gate with a human hold: unresolved → HOLD, routed to the owner and reviewers
        ├── example_3.md     path-scoped gate: config/prod/* changed with no verdict → REJECT
        └── example_4.md     session binding: a verdict about a session of another commit → REFUSE
```

Every example is readable on its own. To run the reference gate on generated fixtures, see the AMEP repository link above.

All names (example-org, example-coding-agent, ada@example.com) are placeholders, and the digests come from AMEP's deterministic **test** keys and fixtures.
