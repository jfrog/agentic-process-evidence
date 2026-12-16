# Release gate: APE process evidence + AMEP verdict

The gate decides whether an artifact may be promoted, from two attestations about it: the APE process evidence and the AMEP verdict statement (an in-toto statement with predicate type `https://github.com/stafordtituss/amep/verdict/v0.3`, on the same subject). It runs a fixed set of checks, then applies the receiver's policy.

## Inputs

| Input | What it is |
|---|---|
| APE process evidence | The in-toto statement with predicate type `https://jfrog.com/evidence/agentic-process/v0.1` |
| AMEP verdict statements | One per session of the process, each in a DSSE envelope (payload type `application/vnd.in-toto+json`, Ed25519) |
| Trusted verifier keys | The verdict signers this receiver trusts, `{keyid: Ed25519 public key}` |
| AMEP packets and key set | The packet each verdict names by digest, and the key set, so every verdict is re-checked rather than trusted |
| Required sessions (optional) | The sessions this release needs, from the receiver's own orchestration, not from the APE evidence |
| Changed paths (path-scoped policies only) | From the repository: the commit's diff against its parent |

## Checks

Each check must pass before the next runs. Any failure ends with **REFUSE**, and no policy decision is made.

1. **Signature.** The envelope verifies under a trusted verifier key, and the payload is an AMEP verdict statement.
2. **Type.** The APE statement carries agentic process evidence and has a subject.
3. **Same subject.** The multiset of subject digests in the verdict equals the one in the APE evidence. A verdict about any other artifact is refused, even when it is validly signed and says `preserved` ([example 4](./examples/example_4.md)).
4. **Re-check.**
   - The packet's sha256 and the key set's JCS sha256 equal the digests the verdict names.
   - The packet's `x-ape.processEvidence.sha256` equals the sha256 of the APE evidence bytes.
   - The packet's `x-ape.sessionLog.sha256` is one of the APE evidence's `sessionsLogs[]` digests.
   - Re-running an AMEP verifier on the packet gives the same verdict record.

   Checks 1, 3 and 4 run for every verdict.
5. **Coverage.** Every digest in the APE evidence's `sessionsLogs[]` has exactly one verdict whose packet names it. A session with no verdict, or with two, is refused: a `preserved` verdict on one session says nothing about another. If the receiver supplies required sessions, each of those must also be declared in `sessionsLogs[]` and assessed, so a session the evidence leaves out is caught too.

## Policy

The decision after the checks is the receiver's. A receiver states it as a table from the verdict (and, if it wants, the changed paths) to a decision. With several sessions, the worst verdict decides: any `violated` is treated as `violated`, then any `unresolved` as `unresolved`, and `preserved` only if every session is `preserved`.

| Decision | Meaning |
|---|---|
| **PASS** | The artifact may be promoted |
| **REJECT** | The artifact is stopped, with the violated calls and their rules, or the reason a verdict was required |
| **HOLD** | A person decides; the gate names the missing evidence (`gaps`) and routes to the APE `owner` and `reviewers` |
| **REFUSE** | A check failed; the verdict can't be used for this artifact |

The examples show one policy each:

| Example | Policy | Case shown | Decision |
|---|---|---|---|
| [1](./examples/example_1.md) | Strict: only `preserved` passes | `violated` on `npm run format` | REJECT |
| [2](./examples/example_2.md) | Human hold: `unresolved` goes to the owner and reviewers | `unresolved`, gap `receipt` | HOLD |
| [3](./examples/example_3.md) | Path-scoped: a verdict is required for `config/prod/*`, optional elsewhere | `config/prod/limits.yaml` changed, no verdict | REJECT |
| [4](./examples/example_4.md) | Same-subject binding, before any policy | a `preserved` verdict about another commit | REFUSE |

The gate decides only on authority. Checks a receiver already runs on the APE evidence (allowed harnesses and models, a named owner, required reviewers) run alongside it, unchanged.
