# ADR 0007: The optional `build` extra moves to mistune 3.4.0; no number depends on it

- Status: accepted
- Date: 2026-12-22

## Context

`pyproject.toml` pins `mistune==3.2.1` in the optional `build` extra (`python-docx` and `mistune`, used only to assemble
the article file outside this repository). `pip-audit` and the advisory database (OSV) list 23 advisories for that
version, 20 of them published more than 60 days before 2026-12-22, none rated critical (7 high, 6 moderate, 10 rated by
CVSS vector only); the first fixed version is 3.3.4, and 3.4.0 has none. The extra is not installed by
`requirements.lock`, by the Dockerfile or by the CI jobs.

## Decision

- The extra pins `mistune==3.4.0`. Nothing else in `pyproject.toml` changes except the version (0.4.1).
- Version 0.4.1 is sealed by a new run in `runs/`. The earlier seals stay as they were.

## Measurement

No module under `src/`, `analysis/`, `scripts/` or `tests/` imports `mistune` (`git grep` finds no import). A full run
(`python run_all.py --full`) in an environment built from `requirements.lock` plus `python-docx==1.2.0` and
`mistune==3.4.0` on CPython 3.14.10 reruns the canonical Monte-Carlo and experiments E1 to E8 and requires every
regenerated value to equal the committed one; its result is the new seal in `runs/` (the stages and the verdict are
in its `manifest.json`).

## Alternatives considered

- Leave the pin: rejected, the advisories are public and the pin buys nothing.
- Drop the extra: rejected, it documents what the article build needs.

## Consequences

The advisories stay open against the `v0.4.0` tag and its Zenodo record. Whether the article-build script runs under
mistune 3.4.0 was not tested here: that script is not part of this repository.
