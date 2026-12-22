# ADR 0004: Analysis file names stay in Portuguese; documentation is in English

- Status: accepted
- Date: 2026-12-21

## Context

The analysis package (`analysis/`) was written alongside the Portuguese edition of the article,
which cites its files by name (`instrumentacao.py`, `sumario.json`,
`HIPOTESES-ANTES-DE-E2-E3.md`). The sealed run records those paths.

## Decision

File, function and key names keep their Portuguese spelling, so that every path in both
editions of the article resolves. Docstrings, comments, the README and the documents are in
English, with translated READMEs beside the English one.

## Consequences

A reader of the English edition meets a few Portuguese identifiers; each module docstring says
what the file does in English.
