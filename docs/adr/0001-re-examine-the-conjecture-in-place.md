# ADR 0001: Re-examine the conjecture in place, without rewriting the record

- Status: accepted
- Date: 2026-12-21

## Context

Versions 0.3.x presented the Saturated Pipeline Conjecture: the p99 latency of the mesh would be
insensitive to the cloud fallback rate because the edge is saturated (utilization near 0.96). The
analysis package added in 0.4.0 measures utilization at 0.59 and 0.74, shows that queueing adds
25 ms to a p99 of 1,577 ms, and that the baseline p99 falls 127 ms when fallback goes from 30% to
4.1%. The conjecture is not supported in the simulator.

## Decision

Keep the original text of the conjecture, the theorem and the provenance record, and add a
status block that says the claim was examined and not supported, with a pointer to the analysis
and the companion article. The simulator under `src/` is not changed.

## Alternatives

- Delete or rewrite the conjecture: removes the record of what was claimed and breaks the line
  numbers the article cites.
- Fix the simulator so that the conjecture holds: changes the object under study after the fact.

## Consequences

Readers see both the claim and its re-examination. The docstrings in `src/` still use the words
of 0.3.2; `docs/code-reference.md` says so.
