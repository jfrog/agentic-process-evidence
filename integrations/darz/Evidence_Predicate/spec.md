# The Dunstan record

This page summarises the evidence predicate. The normative text is the claim format, [`spec/claim-format.md`](https://github.com/BargLabs/dunstan/blob/main/spec/claim-format.md) in the Dunstan repository, with JSON Schemas under `spec/schema/`. Where this page and the claim format differ, the claim format is right. The examples in this folder were written by checker 0.1.26 against claim format 0.1.13.

## What a claim is

A claim is a fact in the agent's completion report that the repository or CI can confirm or contradict. The agent declares its claims in one JSON block:

| Member | Claim |
|---|---|
| `headCommit` | The commit the work ends at |
| `filesChanged` | The files the change touches |
| `tests` | For each test command: the count, the failures, and the CI artifact that holds the result |
| `checks` | How many checks ran and whether all succeeded |
| `references` | Issues or commits the change closes or cites |
| `mergedAt`, `deployedAt` | When it was merged and deployed |

Only declared members are checked. A statement in the prose of the report that the block does not declare is not a claim; the checker can list such statements, but that list is never a verdict.

## The record

A record is an in-toto Statement v1.

| Field | Value |
|---|---|
| `_type` | `https://in-toto.io/Statement/v1` |
| `predicateType` | `https://barglabs.ai/dunstan/record/v0.1` |
| `subject[]` | Two entries: the git commit (`digest.gitCommit`) and the declared block (`digest.sha256`) |
| `predicate.subject` | Repository, pull request number, head commit and merge commit |
| `predicate.report` | The sha256 of the report and where it was read from |
| `predicate.block` | The declared block and its sha256 |
| `predicate.evidence` | What was read from the repository and CI, with the sources |
| `predicate.claims[]` | One row per claim: `check`, `field`, `declared`, `observed`, `verdict`, and `reason` when the verdict is not `pass` |
| `predicate.verdict` | `pass`, `fail` or `unverifiable` |
| `predicate.checker` | Name, version and sha256 of the checker that wrote the record |
| `predicate.digests` | Digests of the claims and the evidence, so the record can be re-computed |
| `predicate.rerun` | The commands that re-compute the verdict offline and re-read the sources |
| `predicate.assurance` | Whether the record is signed and by whom. A record from the command line or the Action is `unsigned`, `self-generated`. A record may be signed with a detached SSH signature (claim format, section 11); a signature attests who issued the record, not that the verdict is correct. |

## Verdicts

| Verdict | Meaning |
|---|---|
| `pass` | Every declared claim agrees with the record |
| `fail` | At least one declared claim is contradicted by the record |
| `unverifiable` | No claim is contradicted, and the record could not settle the block: a row could not be answered (it carries a reason such as `source_unreadable:closing_references`), the declared block was not found, or there are no rows |

The checker fails closed: a claim the record cannot answer is `unverifiable`, never a pass by absence.

## What a verdict does not show

A `pass` shows that the record agrees with what the agent declared. It does not show that the change is correct, that the tests were the right ones, or that the agent declared everything it did. Section 8.2 of the claim format lists the limits.

## Re-running a record

```sh
dunstan verify record.json   # offline: re-computes the verdict from the record
dunstan rerun record.json    # online: re-reads the sources and compares
```
