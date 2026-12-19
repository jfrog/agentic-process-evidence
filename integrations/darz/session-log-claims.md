# Concept note: claims taken from session logs

Status: a proposal for discussion. Nothing in this note is implemented yet. It follows the Darz integration proposed in pull request #24 and changes nothing in the standard.

## The problem

The claim check in the Darz integration compares what an agent declares at the end of its work with the pull request and CI record. Today the agent declares those facts itself, in a small JSON block in its report.

That has two weaknesses:

1. The block is written by the agent, so it varies from one agent and one run to the next, and an agent can leave it out.
2. A change is often the work of more than one session. A block written by the last session cannot speak for an earlier one. The session logs can.

APE session logs already record what each session did, tool call by tool call. This note proposes reading the claims from those logs.

## The proposal

Add a second source of claims beside the declared block:

| Source | Where the claim comes from |
|---|---|
| `declared` | The JSON block the agent wrote in its report (today's behaviour) |
| `observed` | Tool events in the APE session logs bound to the change |

The record says, for every claim, which source it came from and which session and event produced it. Both kinds are checked against the pull request, its commits and its CI runs. A declared claim gets `pass`, `fail` or `unverifiable`. An observed claim gets `pass` or `unverifiable`, with one exception: a commit that a log says the session produced, and that is not in the pull request, is a `fail`.

### Fixed rules, no model

The step that turns a log into claims uses fixed rules over tool events only. No language model takes part, so the same logs always give the same claims, and anyone can re-run the step.

| Log content | Claim produced | Checked against |
|---|---|---|
| `affectedEntities` with a `gitCommit` | The session worked on this commit | The pull request's head commit and its ancestors |
| A completed file-writing tool event (for example `Write` on `postToolUse`) with a path | The session wrote this file | The pull request's file list, by path |
| A shell tool event whose command is on a published list of test commands | The session ran this test command | The CI check runs for the head commit |
| Prompts and the agent's own text (`beforeSubmitPrompt`, `afterAgentResponse`) | Nothing | Not read as a claim |

The last row is deliberate. A sentence such as "all tests pass" in the agent's response is not turned into a claim, because doing so would need a model to read it. A command that is not on the list is reported as unclassified. It is never counted as a pass.

### More than one session

The claims for a change are the union of the claims from every session log bound to it, using `sessionId` and `parentSessionId`. Each claim keeps its session, so a reader can see which session wrote which file.

### Declared and observed together

Where a change has both a declared block and session logs, the record also lists where they differ: a file the agent declared but no session wrote, or a file a session wrote that the agent did not declare. These differences are shown beside the verdict.

### Session logs and no declared block

Where a change has session logs and no declared block, the verdict comes from the logs, by three rules in this order:

1. `fail` if a log says the session produced a commit and that commit is not in the pull request.
2. `pass` if nothing fails, at least one commit or written file from the logs is in the pull request, and the pull request's head commit is among the commits the logs produced.
3. `unverifiable` otherwise, with the reasons. One example is a head commit that no supplied log accounts for.

Test commands, and files a session wrote that are not in the pull request, are reported as context and decide nothing.

## What does not change

- A change with a declared block is judged as it is today. Its verdict is computed from the block, and observed claims and the differences above are reported beside it.
- Existing records are untouched. Observed claims are carried in a draft version of the record type, written only when session logs are supplied.
- The session log's content is not copied into the record. The record holds the tool events the rules read (tool name, path, a matched command) and the digest of each log, and it references the log by `uri + digest` like any other artifact. It holds no prompt and no response text.

## How it sits in APE

As in pull request #24, the result is referenced from alignment-style evidence whose subject is the session log, with the commit kept as a reference. With claims taken from the logs, that fit is closer: the subject of the evidence and the source of the claims are the same object.

One point still does not map. `unverifiable` is neither `ALIGNED` nor `MISALIGNED`. It means the record could not answer, and it should stay a third outcome.

## Open questions for the APE maintainers

1. **`path_hashes`.** What is the hash: a SHA-256 of the file content, or a git object id? The use-case examples carry `null` or the SHA-256 of empty input. Until this is stated, the file rule compares paths only.
2. **`gitCommit`.** Should it be the 40-character id a GitHub repository shows? The use-case examples carry 64 characters and the Testigo examples carry 40. A commit id that cannot match the repository's format is reported as `unverifiable`, never as `fail`.
3. **Shell commands.** None of the use-case example logs has a shell tool event, so the test-command rule cannot be tried on them. Is there a recommended tool name and input shape for shell commands?
4. **Paths.** The examples use absolute local paths. Is there a recommended way to state the repository root, so a path can be mapped to a repository path? A path that cannot be mapped is reported as `unverifiable`.
5. **Binding logs to a change.** For a pull request built by several sessions, what is the recommended way to find all of its session logs?

## Next steps

1. A prototype of the rule step, run on the example logs in this repository and on real session logs, with the counts published: events read, claims produced by kind, and commands left unclassified.
2. If the maintainers agree with the direction, example records and an updated mapping under `integrations/darz/`.
