# Dunstan record to APE mapping

Dunstan side: [claim format](https://github.com/BargLabs/dunstan/blob/main/spec/claim-format.md), record predicate `https://barglabs.ai/dunstan/record/v0.1`. APE side: [`spec/agentic-process-evidence.md`](../../../spec/agentic-process-evidence.md) and the session-alignment examples under `use_cases/`.

## Model

| APE | Dunstan | Notes |
|---|---|---|
| Session | The run that ends with the agent's report | Dunstan does not read the session log. It reads the report, which is the session's final message, from the pull request body, a comment or a file. |
| Session log | Not produced | The record can be referenced from evidence whose subject is the session log. |
| Process | The pull request | `predicate.subject` names the repository, the pull request, the head commit and the merge commit. |
| Alignment evidence | The record | Same shape, different question. Alignment: did the session follow the policies, judged by a model. Claim check: do the declared facts agree with the repository and CI record, with no model. |
| Agent runtime tool | Not applicable | The check runs in CI or from the command line after the session. |

```
APE alignment-style evidence  (subject = session log)
  └─ custom.dunstan.record  ──uri + digest──▶  Dunstan record  (in-toto Statement)
                                                 ├─ subject = head commit + declared block
                                                 └─ predicate.claims[] = declared, observed, verdict
```

## Two ways to reference a record

### 1. Alignment-style evidence on the session log

The subject is the session log, as in the `agentic-session-alignment-evidence.json` examples. The record is referenced under `custom.dunstan`, and the commit the claims are about is kept under `custom.commit`. This is the form shown in [`examples/example_3.json`](./examples/example_3.json).

### 2. Process evidence on the commit

When process evidence already exists for the commit, the record is one more referenced artifact on it, under `custom.dunstan`. The record's own first subject is the same commit (`digest.gitCommit`), so a gate can join the two by digest without trusting either one's prose.

## Fields

How APE evidence is filled from a record.

| APE field | From the record |
|---|---|
| `subject[]` | The session log (`uri` + sha256 of its bytes) in form 1. The commit in form 2: `predicate.subject.headSha` as `digest.gitCommit`. |
| `predicateType` | `https://jfrog.com/evidence/agentic-process/v0.1` |
| `processType` | `claim-check` in the example. A name the maintainers prefer is welcome. |
| `provider.harness` | `predicate.checker.name` and `predicate.checker.version` |
| `provider.agent` | Omitted. The checker is not an agent. |
| `provider.languageModels` | Omitted. No model takes part in the verdict. |
| `custom.dunstan.record` | `uri` of the stored record and the sha256 of its file bytes |
| `custom.dunstan.verdict` | `predicate.verdict`, unchanged: `pass`, `fail` or `unverifiable` |
| `custom.dunstan.claims` | Counts of claim rows by verdict, so a gate can read them without opening the record |
| `custom.dunstan.checker` | `predicate.checker` (name, version, sha256), so a gate can pin the checker |
| `custom.commit` | `predicate.subject.headSha` as a resource descriptor |
| `result` | See below |
| `owner`, `startTimestamp`, `endTimestamp`, `createdAt`, `createdBy` | Set by whoever builds the APE evidence. The record carries no owner. |

## Result

| Dunstan verdict | APE `result` | Notes |
|---|---|---|
| `pass` | `ALIGNED` | The record agrees with every declared claim. |
| `fail` | `MISALIGNED` | The record contradicts at least one declared claim. |
| `unverifiable` | none fits | The record could not settle the block. This is neither a positive nor a negative verdict. |

**Open point for the maintainers.** `unverifiable` does not map to `ALIGNED` or to `MISALIGNED`, and this integration does not fold it into either: reporting it as `ALIGNED` would be a pass by absence, and reporting it as `MISALIGNED` would say a claim is false when the record only failed to answer. `result` is required and its values are fixed by the standard, so carrying a third outcome is a question for `spec/`, which this pull request does not touch. Until it is settled, this folder gives no APE evidence example for an unverifiable record, and a gate should read `custom.dunstan.verdict`, which always carries the record's own verdict. [`examples/example_2.json`](./examples/example_2.json) is a real unverifiable record.

## What does not carry over

- **Scope.** A record covers only what the agent declared. It says nothing about the rest of the session, which is what alignment evidence is for.
- **Signature.** A record from the command line or the Action is unsigned. Integrity in an APE deployment comes from the digest in the reference and from the signature on the APE evidence that carries it.
- **Session identity.** A record names the report by sha256 and source, not by `sessionId`. Whoever builds the APE evidence ties the report to its session.
