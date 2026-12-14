# How the AMEP verdict statement maps to APE

The verdict statement sits next to the APE process evidence on the same subject. This page says which APE fields it relates to and how a verdict is tied to one APE process evidence. Nothing in the APE predicate changes.

## Model

| APE | AMEP verdict statement | Notes |
|---|---|---|
| Process evidence `subject[]` | Statement `subject[]` | The same digests, so a gate finds both statements on the artifact. AMEP uses `name` where APE uses `uri`; the value is the same URL. |
| Session (one entry of `sessionsLogs[]`) | One verdict | A process with several sessions has one verdict per session, all on the same subject. |
| Session log `timeline[]` `preToolUse` | One entry of `predicate.results[]` | `results[].id` is the APE `tool_use_id`. |
| `owner` | The party whose delegation is checked | The owner's signed delegation scope is a context artifact; the `delegation` tag for it is proposed in [#22](https://github.com/jfrog/agentic-process-evidence/issues/22). |
| `owner`, `reviewers[]` | Who an `unresolved` verdict goes to | The verdict names the missing evidence (`gaps`); APE says who to route it to. |
| `result` | Not related | A `COMPLETED` process can have a `violated` verdict ([example 2](./examples/example_2.json)). |
| Alignment evidence | A sibling | Both are a second statement next to the process evidence. Alignment evidence judges intents against policies; the AMEP verdict judges each call's effects against the delegated authority. |

## Binding to one APE process evidence

The verdict names the AMEP packet it was computed from by sha256 (`predicate.packet.sha256`). The packet carries an `x-ape` member that names the APE evidence it came from:

```json
"x-ape": {
  "subject": {"gitCommit": "9b7c5d3e1f2a4b6c8d0e1f2a3b4c5d6e7f8091a2"},
  "processEvidence": {"sha256": "<sha256 of the APE process evidence bytes>"},
  "sessionLog": {"sessionId": "7a1d3c5e-9b2f-4e6a-8c0d-1f3b5d7e9a20", "sha256": "<one of sessionsLogs[].digest.sha256>"}
}
```

So three links tie a verdict to one APE process evidence:

1. **Same subject.** The statement's subject digests equal the APE evidence's subject digests.
2. **Packet → APE evidence.** `x-ape.processEvidence.sha256` is the sha256 of the APE evidence. The verdict signs the packet's digest, so this link is covered by the verifier's signature.
3. **Session log → APE evidence.** `x-ape.sessionLog.sha256` is one of the APE evidence's `sessionsLogs[]` digests.

## Where the verdict's inputs come from

| AMEP input | Source |
|---|---|
| The calls | The APE session log's `preToolUse` events, read only. Nothing is added to the log. |
| The delegation scope | The owner's signed scope, referenced from the APE evidence as a context artifact |
| What each call changed | Signed records from an observer outside the agent (a sandbox host, file-system watcher or git server). These are not part of APE. Without them a command's effects are unknown and the verdict is `unresolved`. |

How the session log becomes an AMEP packet is documented in the AMEP repository, linked from the [README](../README.md).
