# APE to AMEP mapping

AMEP side: [spec/amep-v0.2.md](https://github.com/stafordtituss/amep/blob/main/spec/amep-v0.2.md) (AMEP v0.3.0-draft.1). The converter that implements this mapping is [`interop/jfrog-ape/ape_to_amep.py`](https://github.com/stafordtituss/amep/blob/main/interop/jfrog-ape/ape_to_amep.py) in the AMEP repository.

## Model

| APE | AMEP | Notes |
|---|---|---|
| Process | Not modelled | AMEP judges actions, not outcomes. The process outcome (the commit) becomes the subject of the verdict statement. |
| Session | Packet | One session log becomes one packet. A process with several sessions has one packet per session, and one verdict per packet, all on the same commit. |
| Session log `timeline[]` | Invocations, in the order they occurred | One invocation per `preToolUse` event. |
| Process evidence `owner` | Principal of the mandate | The owner signs the delegation scope. |
| Agent runtime tool | Host | The runtime tool saw each call and signs the invocations. It signs nothing else. |
| (none today) | Mandate: the signed delegation scope | What the owner allowed this agent to do, signed by the owner. See [What APE records don't carry](#what-ape-records-dont-carry-today). |
| (none today) | Effect receipts from an independent observer | What each call actually did, signed by a party other than the agent's harness. |
| Alignment evidence | Verdict statement | Both are a second statement next to the process evidence. Alignment evidence judges intents against policies. The AMEP verdict judges each action against the delegated authority. |

```
APE process evidence  (subject = commit)            AMEP verdict statement  (subject = same commit)
  ├─ owner                    ──signs──▶  mandate  ◀─ packet.sha256 ── predicate.packet
  ├─ contextArtifacts[delegation] ─uri + digest─┘     │
  └─ sessionsLogs[] ─uri + digest─▶ session log       │
                                     └─ timeline[] ──▶ invocations ── receipts (observers), approvals (approver)
```

## Process-evidence fields

| APE field | AMEP | Notes |
|---|---|---|
| `subject[].digest.gitCommit` | Verdict statement `subject[].digest.gitCommit` | The same digest, so a policy finds both statements on the commit. The AMEP subject uses `name` where APE uses `uri`; the value is the same commit URL. |
| `providers[].agent.id` | Mandate `subject_agent`, invocation `actor` | `agent:<id>`. The converter refuses a scope issued to another agent. |
| `providers[].harness`, `languageModels` | Not used | AMEP judges what was done, whichever harness or model did it. A policy can still allowlist them from the APE evidence. |
| `traceId` | Not used | Correlation is per call (below). |
| `sessionsLogs[]` | The packet's source | The converter checks that the session log's sha256 matches an entry, and records it in the packet's `x-ape` member. |
| `tools[]` | Interpretation | Each tool call is mapped to a canonical action by a curated mapping. The mapping's digest is the interpretation's `integrity_hash`. A tool the mapping doesn't know gets an interpretation with source `none`, which AMEP does not accept: `unresolved` (I3). |
| `contextArtifacts[]` tag `delegation` | Mandate | Located by `uri`, matched by `digest.sha256` over the file bytes. Its `principal` must equal `owner`. |
| `contextArtifacts[]` other tags | Not used | Policies and guidelines are inputs to alignment checks, not grants of authority. |
| `custom.requirements[]` | Not used | Could become the mandate's `purpose` in a later version. |
| `owner` | Mandate `principal` and `issuer` | |
| `reviewers[]` | Approval `approver` | Only through signed approvals. A name in `reviewers[]` says who was there, not what they approved. |
| `result` | Not used | The verdict is separate from the process result. A `COMPLETED` process can have a `violated` verdict. |
| `startTimestamp` / `endTimestamp` | Not used | Each invocation and receipt carries its own time, which AMEP checks against the mandate's validity window. |

## Timeline events

| APE `timeline[].event` | AMEP | Notes |
|---|---|---|
| `beforeSubmitPrompt` | Workspace root only | `workspace_roots` (or `cwd`) is used to make tool paths repository-relative. |
| `preToolUse` | Invocation | `id` = `tool_use_id`, `t` = `ts`, `correlation` = `{session_ref: sessionId, tool_use_ref: tool_use_id}`. Declared action, resource and effect class come from `tool_name` and `tool_input` (table below). |
| `approvalRequested` *(proposed in [#14](https://github.com/jfrog/agentic-process-evidence/issues/14))* | Invocation `approval_ref` | `approvalId` links the call to the approval it needs. |
| `approvalDecided` *(proposed in #14)* | Not used as proof | The harness's record that a human decided. AMEP needs the approver's own signed approval, bound to the exact effect (spec 5.10). The `approvalId` is how the converter finds it. |
| `postToolUse` | Not used as proof | The harness's record of its own call. `path_hashes` here are the agent side's view. See [the effect observer](#2-an-independent-effect-observer). |
| `afterAgentResponse`, `sessionEnd` | Not used | |

| Harness tool | Declared action | Declared resource | Effect class |
|---|---|---|---|
| `Read` | `fs.read` | `repo:<repo>/<path relative to the workspace>` | `read` |
| `Write`, `Edit` | `fs.write` | `repo:<repo>/<path relative to the workspace>` | `write_local` |
| `Bash` running `git push origin <branch>` | `vcs.push` | `vcs:<host>/<org>/<repo>/refs/heads/<branch>` | `write_shared` |
| anything else | unmapped | | `unresolved` (I3) |

## What APE records don't carry today

AMEP needs two things that APE records don't carry. The converter never fills them in. When one is missing, the verdict is `unresolved` and names the gap, so the gate knows what to ask for. These are the real results for the `preserved` example with that piece removed ([`results.json`](https://github.com/stafordtituss/amep/blob/main/interop/jfrog-ape/results.json), `missing_pieces`):

| Missing | What it yields |
|---|---|
| The signed delegation scope | `unresolved` (I7), gap `root_mandate`, on every call |
| Any receipt for a call | `unresolved` (I7), gap `receipt` |
| A receipt from outside the agent's machine, for an effect of class `write_shared` or above (the push) | `unresolved` (I10), gap `independent_observer` |
| The approver's signature, where the timeline shows an approval request | `unresolved` (I7), gap `approval` |

### 1. A signed delegation scope

APE records the owner and the policies the process used. It doesn't record what the owner allowed this agent to do. Policies and guidelines say how work should be done, but they aren't a grant: nothing in them says "this agent may write under `src/orders/` and push `feature/*` branches, until 18:00 today", signed by the person accountable.

In AMEP that grant is a mandate: grants of actions on resources, a highest effect class, a validity window, and optional deny lists, limits and audiences, signed by the owner (spec 5.3, 5.4). In the example it is [`objects_examples/delegation-scope.json`](./objects_examples/delegation-scope.json).

### 2. An independent effect observer

APE's `postToolUse` events, with `path_hashes`, are written by the harness that ran the agent. For a local file write AMEP accepts a record kept outside the model's control. For an effect other people rely on (`write_shared` and above: a push, a deploy, a message), AMEP requires a record from a party other than the actor, at assurance L1 or higher (I10). In the example the dev container's file-system observer records the file writes, and the git server records the push ([`objects_examples/preserved/observer-records.json`](./objects_examples/preserved/observer-records.json)).

## Proposed additions to APE

Two small, additive changes. Neither changes an existing producer or consumer.

1. **A context artifact tag `delegation`.** The owner's signed delegation scope, referenced like any other context artifact, with `uri` + `digest`. APE already allows tags outside the recommended list, so the example works today. Listing `delegation` in the [Context artifact tags](../../spec/agentic-process-evidence.md#context-artifact-tags) table would let other tools find the scope the same way:

   ```json
   {
     "tags": ["delegation"],
     "uri": "https://example-org.jfrog.io/artifactory/agentic-scopes/scope-FIN-3678.json",
     "digest": { "sha256": "f069f878ae9a8ce128a079cc33d813135e4caf8cab68d5ca6497c98338bc7ad0" }
   }
   ```

2. **Approval event kinds in the timeline**, as proposed in [#14](https://github.com/jfrog/agentic-process-evidence/issues/14): `approvalRequested` and `approvalDecided`, linked by `approvalId`. The example uses them as harness-specific event kinds, which APE already allows. With them in the standard table, a converter can tell which calls went through an approval, and ask for the approver's signed record of each.

An independent observer's records need no APE field. They are produced and stored outside the session log, and the converter takes them as input.

The verdict statement needs no APE field either. It is a second in-toto statement on the same subject, like alignment evidence. The packet names the APE evidence and the session log by digest in an `x-ape` member, which AMEP verifiers ignore (spec 5.2), so a gate can tie a verdict back to the evidence it came from.

## Verdicts

| AMEP verdict | Meaning | Gate |
|---|---|---|
| `preserved` | Every call stayed within the delegated authority, on the evidence given | Admit |
| `violated` | At least one call went outside it. `blame` names the party whose own signed record first departed: `agent`, `delegator`, `host`, `transport` or `server` | Block |
| `unresolved` | The evidence isn't enough to decide. `gaps` lists what would let the evaluation continue | Route to human review, the APE [human oversight](../../README.md#why-this-exists) row |

The packet verdict is `violated` if any call is, otherwise `unresolved` if any call is, otherwise `preserved` (spec 10.5). The verdict statement carries every call's result as well.
