# AMEP verdict statement

The AMEP verdict is an in-toto statement about one agentic session. Its subject is the session log, the same way the subject of APE's session alignment evidence is the session log. The APE process evidence for the artifact lists that session log in `sessionsLogs[]`, and that is how a verdict relates to the artifact. Nothing in the APE predicate changes.

## Statement

| Field | Value |
|---|---|
| `_type` | `https://in-toto.io/Statement/v1` |
| `subject` | The session log: `uri` is where it is stored, `digest.sha256` is the SHA-256 of its bytes. Both are the same as in the session's `sessionsLogs[]` entry in the APE process evidence. |
| `predicateType` | `https://github.com/stafordtituss/amep/verdict/v0.3` |
| `predicate` | The AMEP verdict record (AMEP spec 10.8) and the mandate it was judged against, below |

The statement is signed in a DSSE envelope (payload type `application/vnd.in-toto+json`, Ed25519) by the verifier that computed it.

## Predicate

| Field | Meaning |
|---|---|
| `mandate` | The owner's delegation scope the session was judged against: `name` (the AMEP mandate id), `uri` (where it is stored) and `digest.sha256` (SHA-256 of the bytes at `uri`). It is the mandate in the evaluated packet. |
| `packet.sha256` | SHA-256 of the exact AMEP packet bytes that were evaluated |
| `keyset.sha256` | SHA-256 of the JCS form of the AMEP key set used |
| `verdict.outcome` | `preserved`, `violated` or `unresolved` for the whole packet: violated if any call is, otherwise unresolved if any call is, otherwise preserved |
| `verdict.invariant` | The AMEP rule that decided it (for example `I2`: an effect outside the delegated grants; `I7`: required evidence missing), or `-` |
| `verdict.blame` | For `violated`, whose own signed record first departed from authority: `agent`, `delegator`, `host`, `transport` or `server` |
| `verdict.gaps` | For `unresolved`, the evidence that would let the evaluation continue, as `{need, ref}` |
| `results[]` | The same, per call: `id` (the APE `tool_use_id`), `outcome`, `invariant`, `blame`, `gaps` |
| `verifier` | Informative: the verifier's name and version |

The verdict record (`packet` to `verifier`) is deterministic: two conforming verifiers given the same packet and key set produce the same bytes. Reasons are free text and are not part of it.

## Policies change

The mandate is named in the verdict, not in the APE evidence. When the owner's delegation scope changes, the same session can be judged again against the new one. That gives a new verdict statement on the same subject, naming the new mandate. The APE evidence and the earlier verdicts stay as they are. A gate says which mandates it accepts (see the Gate spec).

## Binding to the APE evidence

A verdict is tied to one session of one APE process evidence by its subject and by the packet it names, which records the APE evidence's and session log's sha256 in an `x-ape` member. The links are in [`mapping.md`](./mapping.md#binding-to-one-ape-process-evidence). A process with several sessions has one verdict per session and mandate.

## Examples

Decoded statements, one per outcome. Each is a different session of the same task, judged against the same mandate (`scope-FIN-3678`): the agent wrote two files under `src/orders/` and `tests/orders/` and ran `npm run format`, an allowed command.

- [`examples/example_1.json`](./examples/example_1.json): preserved. Every call, including `npm run format`, stayed within the delegated paths.
- [`examples/example_2.json`](./examples/example_2.json): violated, `I2`, blame `agent`, on `toolu_04FORMAT`. The formatter also rewrote `config/prod/limits.yaml`, outside the delegated paths.
- [`examples/example_3.json`](./examples/example_3.json): unresolved, `I7`, gap `receipt` for `toolu_04FORMAT`. There is no observer record of what the formatter wrote.

The `packet.sha256` and `keyset.sha256` values are digests of the AMEP packet and key set the verdict was computed from. The statements are readable on their own; resolving those digests is only needed to re-check a verdict.
