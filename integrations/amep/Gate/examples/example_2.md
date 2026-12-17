# Example 2: gate with a human hold

Like the strict gate in example 1, except that an `unresolved` verdict goes to a person instead of being rejected. The APE `owner` and `reviewers` say who.

## Policy

| AMEP verdict | Decision |
|---|---|
| `preserved` | PASS |
| `violated` | REJECT |
| `unresolved` | HOLD, routed to the APE `owner` and `reviewers` with the missing evidence |
| no AMEP verdict for the artifact's sessions | HOLD, routed the same way |

## Inputs

The agent ran `npm run format`, but the observer has no record of what it wrote. The harness's own `postToolUse` event says the command finished, not what it changed, so it isn't evidence of the effect.

APE process evidence (excerpt):

```json
{
  "subject": [{"digest": {"gitCommit": "2c4e6a8b0d1f3a5c7e9b1d3f5a7c9e1b3d5f7a90"}}],
  "predicateType": "https://jfrog.com/evidence/agentic-process/v0.1",
  "predicate": {
    "sessionsLogs": [{"uri": "https://example-org.jfrog.io/artifactory/agentic-session-logs/3e5a7c9b-1d2f-4a6c-8e0b-2d4f6a8c0e31.json",
                      "digest": {"sha256": "788178b695aa883947fa391370c7ae120489a07879a9762b5575172ac2b47630"}}],
    "result": "COMPLETED", "owner": "ada@example.com", "reviewers": ["ada@example.com"]
  }
}
```

AMEP verdict statement, decoded (excerpt):

```json
{
  "subject": [{"uri": "https://example-org.jfrog.io/artifactory/agentic-session-logs/3e5a7c9b-1d2f-4a6c-8e0b-2d4f6a8c0e31.json",
               "digest": {"sha256": "788178b695aa883947fa391370c7ae120489a07879a9762b5575172ac2b47630"}}],
  "predicateType": "https://github.com/stafordtituss/amep/verdict/v0.3",
  "predicate": {
    "mandate": {"name": "scope-FIN-3678", "digest": {"sha256": "13ac068c1c8dbbcb3a9084106c4343c963b934184b3de6d801be65ee6d6abbc3"}},
    "verdict": {"outcome": "unresolved", "invariant": "I7", "blame": null, "gaps": [{"need": "receipt", "ref": "toolu_04FORMAT"}]},
    "results": [{"id": "toolu_04FORMAT", "outcome": "unresolved", "invariant": "I7", "blame": null,
                 "gaps": [{"need": "receipt", "ref": "toolu_04FORMAT"}]}]
  }
}
```

## Checks

| Check | Result |
|---|---|
| Verdict envelope signed by a trusted verifier key (`release-verifier`) | ok |
| Session: the verdict is about session log `788178b6…`, which the APE evidence declares in `sessionsLogs[]` | ok |
| Mandate: the verdict names `scope-FIN-3678`, which the receiver accepts | ok |
| Re-check: the packet, key set and mandate match what the verdict names, and re-running the verifier gives the same record | ok |
| Coverage: the process's one session has exactly one verdict | ok |

## Decision

**HOLD**: missing a `receipt` for `toolu_04FORMAT`. Routed to owner `ada@example.com` and reviewers `ada@example.com`.

The person either finds the observer's record, so the verdict can be recomputed with it, or decides on the release themselves. A strict gate would reject the same inputs.
