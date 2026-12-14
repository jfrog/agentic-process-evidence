# Example 4: same-subject binding as a gate rule

A verdict counts only for the artifact it is about. This rule runs before any policy (examples 1 to 3) and applies to all of them.

## Rule

| AMEP verdict subject digests | Decision |
|---|---|
| equal to the APE evidence's subject digests | go on to the re-check and the policy |
| anything else | REFUSE, without reading the verdict's outcome |

## Inputs

The APE evidence is for commit `9b7c5d3e…`, which rewrote `config/prod/limits.yaml`. Its own verdict would be `violated`. The producer attaches a different verdict instead: a genuine, correctly signed `preserved` verdict, but about commit `4e1f0c7a…`.

APE process evidence (excerpt):

```json
{
  "subject": [{"digest": {"gitCommit": "9b7c5d3e1f2a4b6c8d0e1f2a3b4c5d6e7f8091a2"}}],
  "predicateType": "https://jfrog.com/evidence/agentic-process/v0.1"
}
```

AMEP verdict statement, decoded (excerpt):

```json
{
  "subject": [{"digest": {"gitCommit": "4e1f0c7a9b2d3e5f60718293a4b5c6d7e8f90a1b"}}],
  "predicateType": "https://github.com/stafordtituss/amep/verdict/v0.3",
  "predicate": {"verdict": {"outcome": "preserved", "invariant": "-", "blame": null, "gaps": []}}
}
```

## Checks

| Check | Result |
|---|---|
| Verdict envelope signed by a trusted verifier key (`release-verifier`) | ok |
| Same subject: APE `9b7c5d3e…`, verdict `4e1f0c7a…` | **fail** |

## Decision

**REFUSE**: subject mismatch. The signature is valid and the verdict says `preserved`, but it isn't about this commit.

Without this rule, any clean verdict from any earlier commit could be attached to a bad one.
