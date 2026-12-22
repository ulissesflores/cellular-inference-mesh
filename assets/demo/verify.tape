# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
#
# Record the README demo GIF: verification of the sealed run, then the tests that lock the article.
#
# This VHS tape types two commands in a clean shell, with no network: the recomputation of the
# SHA-256 checksums of the latest sealed run, then the pytest suite, which locks the headline and
# table numbers of the companion article. The recording shell runs the sealed environment
# (Python 3.14.10).
#
# Inputs
# ------
# - the repository at its final seal (run_all.py and the tests are executed by the tape)
# - the environment variable CIM_PY: the Python interpreter of the sealed environment
#
# Outputs
# -------
# - assets/demo/verify.gif
#
# Usage
# -----
# CIM_PY=/path/to/python3.14 vhs assets/demo/verify.tape
#
# Status
# ------
# No registration status is claimed for this file.
#
# Author
# ------
# Carlos Ulisses Flores (Codex Hash Research Laboratory),
# ORCID https://orcid.org/0000-0002-6034-7765.
# Repository: https://github.com/ulissesflores/cellular-inference-mesh

Output assets/demo/verify.gif
Set Shell "bash"
Set FontSize 16
Set Width 1340
Set Height 300
Set Padding 24
Set Theme "Builtin Dark"
Set TypingSpeed 35ms
Env PS1 "$ "
Env PYTHONDONTWRITEBYTECODE "1"
Hide
Type 'python() { "$CIM_PY" "$@"; } && clear' Enter
Show
Type "# 1. The seal: recompute the checksums of the latest sealed run" Enter
Sleep 400ms
Type 'python -I run_all.py --verify-seal "$(ls -d runs/*/ | tail -1)"' Enter
Sleep 4s
Type "# 2. The tests, which lock the headline and table numbers" Enter
Sleep 400ms
Type "python -m pytest -p no:cacheprovider 2>&1 | tail -n 3" Enter
Wait+Screen@180s /passed/
Sleep 5s
