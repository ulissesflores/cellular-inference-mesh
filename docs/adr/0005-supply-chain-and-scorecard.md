# ADR 0005: Hash-pinned CI, pinned actions, and the Scorecard checks that stay low

- Status: accepted
- Date: 2026-12-21

## Context

Every run of the previous workflow failed at installation: `pyproject.toml` declared both
`license = "Apache-2.0"` and a licence classifier, which current setuptools rejects (PEP 639).
The workflow also installed unpinned packages and used actions by tag.

## Decision

- The CI installs the sealed environment from `.github/requirements/ci.txt` and the lint tools
  from `.github/requirements/lint.txt`, both with `--require-hashes`, and never installs the
  project itself; the classifier was removed.
- Every action is pinned to a full commit SHA; the workflow token is read-only.
- CodeQL, OpenSSF Scorecard and Dependabot run from versioned files; `SECURITY.md` gives the
  private reporting address.
- The lint tool version (ruff 0.17.8) is pinned for CI separately from the sealed environment,
  which keeps the version recorded in `requirements.lock`.

## Consequences

Some Scorecard checks stay low for structural reasons and are not worked around: Code-Review
and Contributors (a single maintainer), Maintained (activity is by release), Fuzzing (property
tests in Python are not detected), and Branch-Protection above the level reachable without a
second reviewer. Dependabot pull requests that change the sealed environment wait for a new,
resealed version.

Known advisory at the time of this version: Pillow 13.0.0, pulled in by matplotlib, is listed in
GHSA-rr9w-vmjp-9cg9 (CVE-2026-137940, published 2026-12-22 UTC, `ImageMath` integer division). No fixed
release exists yet, and no code in this repository calls `ImageMath`; the sealed environment keeps
13.0.0 and the next resealed version takes the fix.
