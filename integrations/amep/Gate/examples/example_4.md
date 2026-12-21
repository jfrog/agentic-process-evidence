# Example 4: session binding as a gate rule

A verdict counts only for the session it is about, and a session counts only for the process evidence that declares it. This rule runs before any policy (examples 1 to 3) and applies to all of them.

## Rule

| AMEP verdict subject `digest.sha256` | Decision |
|---|---|
| one of the APE evidence's `sessionsLogs[]` digests | go on to the mandate, re-check and coverage checks, then the policy |
| anything else | REFUSE, without reading the verdict's outcome |

## Inputs

The APE evidence is for commit `9b7c5d3e…`, whose one session (`af2a1b04…`) rewrote `config/prod/limits.yaml`. Its own verdict would be `violated`. The producer hands the gate a different verdict instead: a genuine, correctly signed `preserved` verdict, but about session `a5136b61…`, which produced commit `4e1f0c7a…`.

APE process evidence (excerpt):

```json
{
  "subject": [{"digest": {"gitCommit": "9b7c5d3e1f2a4b6c8d0e1f2a3b4c5d6e7f8091a2"}}],
  "predicateType": "https://jfrog.com/evidence/agentic-process/v0.1",
  "predicate": {
    "sessionsLogs": [{"uri": "https://example-org.jfrog.io/artifactory/agentic-session-logs/7a1d3c5e-9b2f-4e6a-8c0d-1f3b5d7e9a20.json",
                      "digest": {"sha256": "af2a1b044358eee62af13980ae20a80780a7d018cc1204dde81696ba8f5ea85e"}}]
  }
}
```

AMEP verdict statement, decoded (excerpt):

```json
{
  "subject": [{"uri": "https://example-org.jfrog.io/artifactory/agentic-session-logs/5f0c2a9e-7d41-4b8a-9c3e-2a6d8b1f4e70.json",
               "digest": {"sha256": "a5136b61971674a2b0ea2b3736810917e8f9a7b4811c9468b8c2bb416ae9baa4"}}],
  "predicateType": "https://github.com/stafordtituss/amep/verdict/v0.3",
  "predicate": {
    "mandate": {"name": "scope-FIN-3678", "digest": {"sha256": "13ac068c1c8dbbcb3a9084106c4343c963b934184b3de6d801be65ee6d6abbc3"}},
    "verdict": {"outcome": "preserved", "invariant": "-", "blame": null, "gaps": []}
  }
}
```

## Checks

| Check | Result |
|---|---|
| Verdict envelope signed by a trusted verifier key (`release-verifier`) | ok |
| Session: the APE evidence declares `af2a1b04…`; the verdict is about `a5136b61…` | **fail** |

## Decision

**REFUSE**: the verdict is about a session this process evidence doesn't declare. The signature is valid and the verdict says `preserved`, but it isn't about this commit's session.

Without this rule, any clean verdict from any earlier session could be attached to a bad commit.
