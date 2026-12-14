# Example 2: gate with a human hold

Like the strict gate in example 1, except that an `unresolved` verdict goes to a person instead of being rejected. The APE `owner` and `reviewers` say who.

## Policy

| AMEP verdict | Decision |
|---|---|
| `preserved` | PASS |
| `violated` | REJECT |
| `unresolved` | HOLD, routed to the APE `owner` and `reviewers` with the missing evidence |
| no AMEP verdict on the artifact | HOLD, routed the same way |

## Inputs

The agent ran `npm run format`, but the observer has no record of what it wrote. The harness's own `postToolUse` event says the command finished, not what it changed, so it isn't evidence of the effect.

APE process evidence (excerpt):

```json
{
  "subject": [{"digest": {"gitCommit": "2c4e6a8b0d1f3a5c7e9b1d3f5a7c9e1b3d5f7a90"}}],
  "predicateType": "https://jfrog.com/evidence/agentic-process/v0.1",
  "predicate": {"result": "COMPLETED", "owner": "ada@example.com", "reviewers": ["ada@example.com"]}
}
```

AMEP verdict statement, decoded (excerpt):

```json
{
  "subject": [{"digest": {"gitCommit": "2c4e6a8b0d1f3a5c7e9b1d3f5a7c9e1b3d5f7a90"}}],
  "predicateType": "https://github.com/stafordtituss/amep/verdict/v0.3",
  "predicate": {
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
| Same subject: both are about commit `2c4e6a8b…` | ok |
| Re-check: the packet and key set match the digests the verdict names, and re-running the verifier gives the same record | ok |

## Decision

**HOLD**: missing a `receipt` for `toolu_04FORMAT`. Routed to owner `ada@example.com` and reviewers `ada@example.com`.

The person either finds the observer's record, so the verdict can be recomputed with it, or decides on the release themselves. A strict gate would reject the same inputs.
