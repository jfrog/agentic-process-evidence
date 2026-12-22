# Darz integration: a claim check beside session alignment

Darz is Barg Labs' set of checks for changes written by AI coding agents. This integration covers one of them, the claim check, which is published as [Dunstan](https://github.com/BargLabs/dunstan).

When an agent finishes, it reports what it did: which commit, which files, which tests ran, which issues it closed. Dunstan compares each of those declared facts with the repository's own record (the pull request, its commits and its CI runs) and writes a record with a verdict per claim: `pass`, `fail` or `unverifiable`. No model takes part in the verdict, and anyone can re-run it from the record.

Nothing in the standard changes. A Dunstan record is an in-toto Statement, and it is referenced from APE evidence the same way as any other artifact, with `uri + digest`.

## Links to the project

- Checker, GitHub Action, MCP server and the claim format: <https://github.com/BargLabs/dunstan> (code AGPL-3.0-only; the claim format specification under `spec/` is Apache-2.0)
- Claim format: [`spec/claim-format.md`](https://github.com/BargLabs/dunstan/blob/main/spec/claim-format.md), with JSON Schemas in `spec/schema/`
- How a record reads in in-toto and SLSA terms: [`docs/interop.md`](https://github.com/BargLabs/dunstan/blob/main/docs/interop.md)
- Barg Labs: <https://barglabs.ai>

## What it is good for

### Problem statement

APE evidence shows, with a signature, what an agent said and did in a session. The APE paper is clear that a valid signature does not show that the claims inside the payload are true. An agent's last message often carries exactly such claims: "all 128 tests pass", "closes #17", "changed only these two files". In an autonomous process nobody reads that message before a gate relies on it.

Session alignment asks whether the session followed the organization's policies, and a language model answers. The claim check asks a narrower question that needs no model: do the facts the agent declared agree with the pull request and CI record? The two sit side by side. The claim check settles what the record can settle, and alignment covers the rest.

### Usage flows

1. **Autonomous code development.** The agent opens a pull request and ends its session with a report. The claim check runs in CI on that pull request and writes a record. The process evidence for the commit references the record, and the gate reads the verdict.
2. **Human in the loop.** The same check runs before a person reviews, so the reviewer sees which statements in the agent's report the record confirms, contradicts or cannot answer.
3. **Audit.** An auditor who holds a record re-computes its verdict offline (`dunstan verify record.json`), or re-reads the sources (`dunstan rerun record.json`), without access to the organization's systems beyond the repository.

### Relevant regulations

No regulation names this check, and this integration makes no compliance claim. Records of this kind are used as supporting evidence for change-management and secure-development controls that ask how a change was reviewed and tested before release, for example in SOC 2 change management, the NIST Secure Software Development Framework and the EU Cyber Resilience Act's requirements on development processes.

## How to integrate

### Prerequisites

- A repository on GitHub or GitLab where agents open pull requests or merge requests.
- The agent declares its completion facts in a small JSON block in its report (the pull request body, a comment or a file). `npx -y dunstan template --base main` writes the block.
- For test-count claims, CI uploads a test result artifact (JUnit) that the check can read.
- A read-only token. Every request the checker makes is a read.

### Touched elements

| Element | Touched | How |
|---|---|---|
| Runtime | no | The agent only adds a declared block to its report. |
| Session logs | read as reference | The report is the session's final message. The record can be referenced from evidence whose subject is the session log. |
| Evidence | yes | A new evidence predicate, `https://barglabs.ai/dunstan/record/v0.1`, referenced from APE evidence by `uri + digest`. |
| Gates | not in this folder | A gate reads the verdict from the evidence. Example policies are left to the GRC system where APE is implemented. |

### Technical integration: the points of integration

1. Run the check on the pull request, in CI (`uses: BargLabs/dunstan@<pinned commit>`) or from the command line (`dunstan check --repo <owner/name> --pr <n> --report-pr-body --out record.json`).
2. Store `record.json` where your evidence lives. Its identity is the sha256 of the file bytes.
3. Reference it from APE evidence. [`Evidence_Predicate/mapping.md`](./Evidence_Predicate/mapping.md) gives two ways: from alignment-style evidence whose subject is the session log, or from process evidence whose subject is the commit.
4. Sign the evidence the way you sign other APE evidence. A record written by the command line or the Action is unsigned and says so in `predicate.assurance`.

### Recommended lifecycle

Run the check on every pull request event that changes the head commit or the report, keep the record for as long as the release is kept, and re-run it at audit time. A verdict of `unverifiable` is not a pass. Treat it as "the record could not answer" and decide in the gate what that means for the change.

## Integration contents

| Path | What it is |
|---|---|
| [Evidence_Predicate/spec.md](./Evidence_Predicate/spec.md) | The Dunstan record in brief, with links to the full claim format |
| [Evidence_Predicate/mapping.md](./Evidence_Predicate/mapping.md) | How a record maps to APE evidence, and the one point that does not map |
| [Evidence_Predicate/examples/example_1.json](./Evidence_Predicate/examples/example_1.json) | A real record with verdict `pass`: four claims on a public pull request |
| [Evidence_Predicate/examples/example_2.json](./Evidence_Predicate/examples/example_2.json) | A real record of the same pull request with verdict `unverifiable`: the closing reference could not be read without a token |
| [Evidence_Predicate/examples/example_3.json](./Evidence_Predicate/examples/example_3.json) | Alignment-style APE evidence on a session log that references the record in example 1 |

`Agent_Runtime_Tool/` and `Gate/` are not applicable.

Examples 1 and 2 are real and unmodified: they are the records published at [`cases/cejel-408-closes`](https://github.com/BargLabs/dunstan/tree/8b1b5b0ed4ee9320d49f71632fd2afa7c0554f94/cases/cejel-408-closes) for the public pull request BargLabs/cejel#408. Example 3 is **unsigned on purpose** and illustrative: its session log, owner and timestamps are placeholders in the style of the use-case examples, while the commit and the referenced record are real.
