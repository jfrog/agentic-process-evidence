# AMEP integration

[AMEP](https://github.com/stafordtituss/amep) (Agentic Mandate Evidence Protocol, Apache 2.0, with an [IETF draft](https://github.com/stafordtituss/amep/tree/main/ietf)) produces **authority verdicts**. AMEP evaluates the signed evidence of an agent session and says, for each action, whether it stayed within the authority that was delegated to the agent at the time it happened. Anyone holding the evidence can re-run the check.

This directory shows how AMEP plugs into APE. Nothing in the standard changes. The AMEP verdict is a second in-toto statement with the same subject as the process evidence, the same way alignment evidence sits next to it.

## What AMEP adds

APE answers **which** agent, model, tools, owner and reviewers were involved in a process, and keeps each session's timeline.

AMEP answers **whether each action in the session stayed within the authority the owner delegated to the agent**, at the time it happened, checked by a party other than the agent and its harness. The answer is one of three outcomes:

- **preserved:** every action stayed within the delegated authority;
- **violated:** at least one action went outside it. The verdict names the action, the rule it broke, and whose own signed record first departed from authority (`blame`: the agent, a delegator, the host, the transport or the executing server);
- **unresolved:** the evidence isn't enough to decide. The verdict names the missing evidence (`gaps`), for example a missing approval for one call, so a reviewer knows what to ask for.

The verdict names the evidence it was computed from by digest, so it can be re-checked rather than trusted.

## How the two fit in a release gate

```
commit 4e1f0c7…
  ├─ APE process evidence      (predicateType https://jfrog.com/evidence/agentic-process/v0.1)
  │    owner, reviewers, providers, tools, sessionsLogs[], contextArtifacts[] (incl. the delegation scope)
  └─ AMEP verdict statement    (predicateType https://github.com/stafordtituss/amep/verdict/v0.3)
       verdict: preserved | violated | unresolved, per-action results, blame, gaps
```

Both statements have the same subject, the commit's `gitCommit` digest. A policy can then:

- **admit** a commit with an AMEP verdict `preserved` from a trusted verifier, next to the APE checks it already runs (allowlisted harness and models, named owner, and so on);
- **block** a commit whose verdict is `violated`, naming the action;
- **route `unresolved` to human review**, with the `gaps` and the APE `owner` and `reviewers`. This is APE's [human oversight](../../README.md#why-this-exists) capability: a human looks only where the evidence couldn't decide.

[`gate.py`](./gate.py) is a small reference check that does exactly this over the two statements (see [verification.md](./verification.md)).

## Where the verdict comes from

An APE runtime tool, or a separate converter, turns each session into an AMEP packet. The converter is [`interop/jfrog-ape/ape_to_amep.py`](https://github.com/stafordtituss/amep/blob/main/interop/jfrog-ape/ape_to_amep.py) in the AMEP repository.

The packet holds:

- the owner's signed **delegation scope**, which the process evidence references as a context artifact tagged `delegation`;
- one **invocation** per `preToolUse` event, signed by the runtime tool;
- **receipts** of what each call did, signed by observers outside the agent;
- the **approvals** behind `approvalRequested` events, signed by the approver.

A verifier evaluates the packet and signs the verdict statement on the commit.

APE records don't carry a signed delegation scope or an independent observer's record today. Without them the verdict is `unresolved`, and it names the missing piece. [mapping.md](./mapping.md) has the field-by-field mapping, what each missing piece yields, and two small additive suggestions:

- a `delegation` context-artifact tag;
- the approval event kinds from [#14](https://github.com/jfrog/agentic-process-evidence/issues/14).

## Contents

| File | What it is |
|---|---|
| [mapping.md](./mapping.md) | APE to AMEP mapping: model, process-evidence fields, timeline events, what's missing, proposed additions |
| [verification.md](./verification.md) | Runnable steps: install the verifier, verify the example, run the policy check over both statements |
| [gate.py](./gate.py) | Reference release-gate check over an APE process evidence and an AMEP verdict on the same commit |
| [objects_examples/](./objects_examples/) | The worked example (below) |

## The example

The example is one fictional code-development process with one session, in `example-org/orders-service`:

- the agent reads the development guidelines;
- it writes `src/orders/rate_limit.py` and its test;
- it pushes a feature branch after the developer approves.

The owner delegated three things: read anything in the repository, write under `src/orders/` and `tests/orders/`, and push `feature/*` branches.

| Variant | What differs | AMEP verdict | Gate |
|---|---|---|---|
| `preserved` | | **preserved**, all four calls | ADMIT |
| `violated` | the agent also writes `config/prod/limits.yaml`, outside the delegated paths | **violated** (I2), blame `agent`, on that call | BLOCK |
| `unresolved` | the same session and commit as `preserved`; the timeline says the developer approved the push, but the approver's signed approval is missing | **unresolved** (I7), gap `approval` | HUMAN REVIEW |

| File | What it is |
|---|---|
| `preserved/`, `violated/` `ape-process-evidence.json` | APE process evidence on the commit (unsigned, as in the use-case examples) |
| `preserved/`, `violated/` `ape-session-log.json` | The session log it references by digest. Approvals use the `approvalRequested` / `approvalDecided` kinds proposed in #14 |
| `preserved/`, `violated/` `observer-records.json` | Receipts signed by the workspace observer and the git server |
| `delegation-scope.json` | The owner's signed delegation scope, referenced from `contextArtifacts[]` with tag `delegation` |
| `approval-records.json` | The developer's signed approval of the exact push |
| `<variant>/amep-packet.json` | The AMEP packet derived from the APE evidence |
| `<variant>/amep-verdict.dsse.json` | The AMEP verdict: an in-toto statement on the commit, in a DSSE envelope |
| `<variant>/amep-verdict.statement.json` | The same statement, decoded, for reading |
| `keys.json`, `verifier-key.json` | The AMEP key set, and the verdict signer's public key |

Every signature and verdict was produced by AMEP's own tooling (`amep-protocol` 0.3.9) with AMEP's deterministic **test** keys, so the files reproduce byte for byte (`make_examples.py --check` in the AMEP repository). The organisation, harness, agent and model names are placeholders.
