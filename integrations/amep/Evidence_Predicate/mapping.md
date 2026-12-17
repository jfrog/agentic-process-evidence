# How the AMEP verdict statement maps to APE

The verdict statement is about one session: its subject is the session log. This page says which APE fields it relates to and how a verdict is tied to one session of one APE process evidence. Nothing in the APE predicate changes.

## Model

| APE | AMEP verdict statement | Notes |
|---|---|---|
| Session (one entry of `sessionsLogs[]`) | Statement `subject[]` | The same `uri` and `digest.sha256`, as in APE's session alignment evidence. |
| Process evidence `subject[]` (the artifact) | Reached through the process evidence | A gate takes the process evidence for the artifact and looks up a verdict for each of its `sessionsLogs[]` digests. |
| Session log `timeline[]` `preToolUse` | One entry of `predicate.results[]` | `results[].id` is the APE `tool_use_id`. |
| `owner` | The party whose delegation is checked | The verdict names the owner's delegation scope in `predicate.mandate`. APE doesn't reference it, so a newer scope can be used later. |
| `owner`, `reviewers[]` | Who an `unresolved` verdict goes to | The verdict names the missing evidence (`gaps`); APE says who to route it to. |
| `result` | Not related | A `COMPLETED` process can have a `violated` verdict ([example 2](./examples/example_2.json)). |
| Session alignment evidence | A sibling | Both are statements about the session log. Alignment evidence judges intents against policies; the AMEP verdict judges each call's effects against the delegated authority. |

## Binding to one APE process evidence

The verdict names the AMEP packet it was computed from by sha256 (`predicate.packet.sha256`). The packet carries an `x-ape` member that names the APE evidence and session log it came from:

```json
"x-ape": {
  "subject": {"gitCommit": "9b7c5d3e1f2a4b6c8d0e1f2a3b4c5d6e7f8091a2"},
  "processEvidence": {"sha256": "<sha256 of the APE process evidence bytes>"},
  "sessionLog": {"sessionId": "7a1d3c5e-9b2f-4e6a-8c0d-1f3b5d7e9a20", "sha256": "<one of sessionsLogs[].digest.sha256>"}
}
```

So three links tie a verdict to one session of one APE process evidence:

1. **Subject → APE evidence.** The statement's subject `digest.sha256` is one of the APE evidence's `sessionsLogs[]` digests.
2. **Packet → session log.** `x-ape.sessionLog.sha256` equals the statement's subject digest. The verdict signs the packet's digest, so this link is covered by the verifier's signature.
3. **Packet → APE evidence.** `x-ape.processEvidence.sha256` is the sha256 of the APE evidence.

The artifact is reached through the APE evidence's own subject, not through the verdict.

## Where the verdict's inputs come from

| AMEP input | Source |
|---|---|
| The calls | The APE session log's `preToolUse` events, read only. Nothing is added to the log. |
| The delegation scope | The owner's signed scope that the receiver wants the session judged against. It is not part of APE; the verdict names it in `predicate.mandate`. |
| What each call changed | Signed records from an observer outside the agent (a sandbox host, file-system watcher or git server). These are not part of APE. Without them a command's effects are unknown and the verdict is `unresolved`. |

A separate converter builds the AMEP packet from these, after the APE process evidence has been created and persisted. How the session log becomes an AMEP packet is documented in the AMEP repository, linked from the [README](../README.md).
