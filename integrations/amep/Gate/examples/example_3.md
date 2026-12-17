# Example 3: path-scoped gate

An AMEP verdict is required when a commit changes anything under `config/prod/`, and optional elsewhere. The gate takes the changed paths from the repository (the commit's diff against its parent), not from the agent's own records.

## Policy

| Commit changes `config/prod/*`? | AMEP verdict | Decision |
|---|---|---|
| yes | `preserved` | PASS |
| yes | `violated` or `unresolved` | REJECT |
| yes | none | REJECT: verdict required |
| no | `violated` | REJECT |
| no | `preserved`, `unresolved` or none | PASS on the receiver's usual APE checks |

## Inputs

Changed paths, from `git diff --name-only 9b7c5d3e^ 9b7c5d3e`:

```
config/prod/limits.yaml
src/orders/rate-limit.ts
tests/orders/rate-limit.test.ts
```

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

AMEP verdict statement: none has session log `af2a1b04…` as its subject.

## Checks

| Check | Result |
|---|---|
| Scope: a changed path matches `config/prod/*` (`config/prod/limits.yaml`) | verdict required |
| An AMEP verdict for the commit's session (`af2a1b04…`) | none found |

## Decision

**REJECT**: `config/prod/limits.yaml` changed, and there's no AMEP verdict for the commit's session.

If the commit had touched only `src/orders/` and `tests/orders/`, the same inputs would pass on the APE checks alone.
