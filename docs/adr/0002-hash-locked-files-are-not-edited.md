# ADR 0002: Hash-locked files are not edited; their documentation lives beside them

- Status: accepted
- Date: 2026-12-21

## Context

The SHA-256 values of the five simulator files are recorded in
`output/experiment_provenance.json`; the article prints the SHA-256 of the pre-registered
hypotheses and cites three documents by line number. Adding a licence header or reformatting
those files would change the values or move the lines.

## Decision

Those files keep their bytes. Their licence is declared in `REUSE.toml`, their purpose, inputs
and outputs in `docs/code-reference.md`, and the formatter excludes `src/` (`pyproject.toml`).
Every other code file carries an SPDX header and a numpy-style docstring; CI runs the formatter
on it and `interrogate -f 100 --exclude src` checks that every function has a docstring.

## Alternatives

- Edit and re-record the hashes: the printed values in the article would stop matching.

## Consequences

`reuse lint` passes without touching the files; the CI checks the recorded hashes on every push.
