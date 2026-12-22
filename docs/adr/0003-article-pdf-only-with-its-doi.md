# ADR 0003: The article enters the repository only with its own DOI

- Status: accepted
- Date: 2026-12-21

## Context

A Zenodo deposit is permanent. The companion article (Codex Hash Research Report 2026-09) has
its own record, separate from this software record (concept DOI 10.5281/zenodo.20108648).

## Decision

`docs/paper/` is ignored until the article's record has a DOI. The PDF and DOCX of each edition
are added in the same version that prints that DOI, and the two records are linked through
`related_identifiers`.

## Consequences

Version 0.4.0 of the software is cited by the article through the software's concept DOI; the
article's DOI is added to `CITATION.cff`, `codemeta.json`, `.zenodo.json` and the README in the
version that adds the PDFs.
