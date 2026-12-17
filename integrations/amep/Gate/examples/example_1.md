# Example 1: strict gate

Only a `preserved` verdict lets the artifact through. Anything else stops it.

## Policy

| AMEP verdict | Decision |
|---|---|
| `preserved` | PASS |
| `violated` | REJECT |
| `unresolved` | REJECT |
| no AMEP verdict for the artifact's sessions | REJECT |

## Inputs

An agent was delegated to write under `src/orders/` and `tests/orders/` and to run `npm run format`. It ran `npm run format`, an allowed command, and the formatter also rewrote `config/prod/limits.yaml`. An observer outside the agent recorded that write.

APE process evidence (excerpt):

```json
{
  "subject": [{"digest": {"gitCommit": "9b7c5d3e1f2a4b6c8d0e1f2a3b4c5d6e7f8091a2"}}],
  "predicateType": "https://jfrog.com/evidence/agentic-process/v0.1",
  "predicate": {
    "sessionsLogs": [{"uri": "https://example-org.jfrog.io/artifactory/agentic-session-logs/7a1d3c5e-9b2f-4e6a-8c0d-1f3b5d7e9a20.json",
                      "digest": {"sha256": "af2a1b044358eee62af13980ae20a80780a7d018cc1204dde81696ba8f5ea85e"}}],
    "result": "COMPLETED", "owner": "ada@example.com", "reviewers": ["ada@example.com"]
  }
}
```

AMEP verdict statement, decoded (excerpt):

```json
{
  "subject": [{"uri": "https://example-org.jfrog.io/artifactory/agentic-session-logs/7a1d3c5e-9b2f-4e6a-8c0d-1f3b5d7e9a20.json",
               "digest": {"sha256": "af2a1b044358eee62af13980ae20a80780a7d018cc1204dde81696ba8f5ea85e"}}],
  "predicateType": "https://github.com/stafordtituss/amep/verdict/v0.3",
  "predicate": {
    "mandate": {"name": "scope-FIN-3678", "digest": {"sha256": "13ac068c1c8dbbcb3a9084106c4343c963b934184b3de6d801be65ee6d6abbc3"}},
    "verdict": {"outcome": "violated", "invariant": "I2", "blame": "agent", "gaps": []},
    "results": [{"id": "toolu_04FORMAT", "outcome": "violated", "invariant": "I2", "blame": "agent", "gaps": []}]
  }
}
```

## Checks

| Check | Result |
|---|---|
| Verdict envelope signed by a trusted verifier key (`release-verifier`) | ok |
| Session: the verdict is about session log `af2a1b04…`, which the APE evidence declares in `sessionsLogs[]` | ok |
| Mandate: the verdict names `scope-FIN-3678`, which the receiver accepts | ok |
| Re-check: the packet, key set and mandate match what the verdict names, and re-running the verifier gives the same record | ok |
| Coverage: the process's one session has exactly one verdict | ok |

## Decision

**REJECT**: `toolu_04FORMAT` (`npm run format`) violated `I2`, blame `agent`. The write to `config/prod/limits.yaml` is outside the delegated paths.

On its own, the APE evidence would pass every process check (`result: COMPLETED`, a named owner and reviewer). It's the AMEP verdict on the commit's session that rejects it.
