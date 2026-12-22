# Security policy

## Supported versions

| Version | Supported |
|---|---|
| 0.4.x | yes |
| 0.3.x | no (archived on Zenodo; superseded by 0.4.0) |

## Reporting a vulnerability

Please report a vulnerability privately through GitHub's private vulnerability reporting:
https://github.com/ulissesflores/cellular-inference-mesh/security/advisories/new

Do not open a public issue for a security problem. Describe the affected file or workflow, the
steps to reproduce and the impact you expect. You will receive an acknowledgement within 14 days.
A fix or a documented decision follows within 90 days, and coordinated disclosure happens after
the fix is released, with credit to the reporter unless anonymity is requested.

## Scope

This repository is research software: a discrete-event simulator, its analysis scripts and the
verification harness of a sealed run. It runs no service and holds no credentials. Relevant
reports include supply-chain issues in the workflows (pinned actions, hash-pinned requirements),
code execution through the analysis scripts, and any defect that would let a modified file pass
`python run_all.py --verify-seal`.
