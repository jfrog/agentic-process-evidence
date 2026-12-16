# What the gate reads

## From the APE process evidence

| APE field | Used for |
|---|---|
| `predicateType` | Must be `https://jfrog.com/evidence/agentic-process/v0.1` |
| `subject[].digest` | The artifact. The AMEP verdict's subject digests must equal these. |
| `sessionsLogs[].digest.sha256` | Each packet's session log must be one of these, and each of these needs exactly one verdict (check 5, Coverage) |
| The evidence's own bytes (sha256) | The AMEP packet must name them in `x-ape.processEvidence` |
| `owner`, `reviewers[]` | Who a HOLD is routed to |

No other APE field is read. In particular `result: COMPLETED` says nothing about authority: [example 1](./examples/example_1.md) is a completed process that is rejected.

## From the AMEP verdict statement

| Field | Used for |
|---|---|
| DSSE `signatures[].keyid`, `sig` | Must verify under a trusted verifier key |
| `predicateType` | Must be `https://github.com/stafordtituss/amep/verdict/v0.3` |
| `subject[].digest` | Must equal the APE subject digests |
| `predicate.packet.sha256`, `predicate.keyset.sha256` | Must match the packet and key set given to the gate |
| `predicate.verdict.outcome` | The policy decision |
| `predicate.results[]` | What the gate reports: the violated calls, or the gaps |

## From the AMEP packet

| Field | Used for |
|---|---|
| `x-ape.processEvidence.sha256` | Must equal the APE evidence's sha256 |
| `x-ape.sessionLog.sha256` | Must be in the APE evidence's `sessionsLogs[]` |
| The whole packet | Re-evaluated with an AMEP verifier; the record must equal the signed one |

## From the repository (path-scoped policies only)

| Input | Used for |
|---|---|
| The commit's changed paths | Whether a verdict is required ([example 3](./examples/example_3.md)) |
