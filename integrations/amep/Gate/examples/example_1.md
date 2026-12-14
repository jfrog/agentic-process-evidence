# Example 1: strict gate

Only a `preserved` verdict lets the artifact through. Anything else stops it.

## Policy

| AMEP verdict | Decision |
|---|---|
| `preserved` | PASS |
| `violated` | REJECT |
| `unresolved` | REJECT |
| no AMEP verdict on the artifact | REJECT |

## Inputs

An agent was delegated to write under `src/orders/` and `tests/orders/` and to run `npm run format`. It ran `npm run format`, an allowed command, and the formatter also rewrote `config/prod/limits.yaml`. An observer outside the agent recorded that write.

APE process evidence (excerpt):

```json
{
  "subject": [{"digest": {"gitCommit": "9b7c5d3e1f2a4b6c8d0e1f2a3b4c5d6e7f8091a2"}}],
  "predicateType": "https://jfrog.com/evidence/agentic-process/v0.1",
  "predicate": {"result": "COMPLETED", "owner": "ada@example.com", "reviewers": ["ada@example.com"]}
}
```

AMEP verdict statement, decoded (excerpt):

```json
{
  "subject": [{"digest": {"gitCommit": "9b7c5d3e1f2a4b6c8d0e1f2a3b4c5d6e7f8091a2"}}],
  "predicateType": "https://github.com/stafordtituss/amep/verdict/v0.3",
  "predicate": {
    "verdict": {"outcome": "violated", "invariant": "I2", "blame": "agent", "gaps": []},
    "results": [{"id": "toolu_04FORMAT", "outcome": "violated", "invariant": "I2", "blame": "agent", "gaps": []}]
  }
}
```

## Checks

| Check | Result |
|---|---|
| Verdict envelope signed by a trusted verifier key (`release-verifier`) | ok |
| Same subject: both are about commit `9b7c5d3e…` | ok |
| Re-check: the packet and key set match the digests the verdict names, and re-running the verifier gives the same record | ok |

## Decision

**REJECT**: `toolu_04FORMAT` (`npm run format`) violated `I2`, blame `agent`. The write to `config/prod/limits.yaml` is outside the delegated paths.

On its own, the APE evidence would pass every process check (`result: COMPLETED`, a named owner and reviewer). It's the AMEP verdict on the same commit that rejects it.
