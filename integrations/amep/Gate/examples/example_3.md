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
  "predicate": {"result": "COMPLETED", "owner": "ada@example.com", "reviewers": ["ada@example.com"]}
}
```

AMEP verdict statement: none is attached to commit `9b7c5d3e…`.

## Checks

| Check | Result |
|---|---|
| Scope: a changed path matches `config/prod/*` (`config/prod/limits.yaml`) | verdict required |
| An AMEP verdict on commit `9b7c5d3e…` | none found |

## Decision

**REJECT**: `config/prod/limits.yaml` changed, and there's no AMEP verdict for the commit.

If the commit had touched only `src/orders/` and `tests/orders/`, the same inputs would pass on the APE checks alone.
