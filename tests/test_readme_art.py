# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Lock the numbers the README artwork prints to the sealed data.

Purpose
-------
``assets/brand/make_brand.py`` draws the finding cards and the results figure. Each number on
them comes from ``numbers()`` and ``curves()`` (pure functions, nothing drawn). Every assert
compares the value, rounded as the card prints it, with the literal that appears on the card;
the claim is named in the comment. If the data change, the artwork must change with them.

Inputs
------
``assets/brand/make_brand.py`` (imported by path, matplotlib only, no libraqm needed) and
``analysis/resultados/sumario.json`` through it.

Outputs
-------
Pass or fail under pytest; nothing is written.

Usage
-----
``python -m pytest -q tests/test_readme_art.py``

Status
------
No registration status is claimed for this file.

Author
------
Carlos Ulisses Flores (Codex Hash Research Laboratory),
ORCID https://orcid.org/0000-0002-6034-7765.
Repository: https://github.com/ulissesflores/cellular-inference-mesh
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_SPEC = importlib.util.spec_from_file_location("make_brand", ROOT / "assets/brand/make_brand.py")
MB = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(MB)
N = MB.numbers()
C = MB.curves()


def test_card_a_utilisation():
    """Card (a): edge utilization 59% (baseline) and 74% (proposed) against the ~96% assumed."""
    assert (N["rho"]["baseline"], N["rho"]["proposed"]) == (59, 74)
    assert N["rho"]["assumed"] == 96  # quoted claim of the earlier versions, not a measurement


def test_card_b_queue():
    """Card (b): the queue adds 25 ms to a p99 of 1,577 ms (1.6%)."""
    assert (N["queue"]["ms"], N["queue"]["p99_ms"], N["queue"]["share_pct"]) == (25, 1577, 1.6)


def test_card_c_fall():
    """Card (c): baseline p99 1,740 -> 1,613 ms, a fall of 127 ms from 30% to 4.1% fallback."""
    f = N["fall"]
    assert (f["pi_from"], f["pi_to"]) == (30, 4.1)
    assert (f["p99_from"], f["p99_to"], f["delta_ms"]) == (1740, 1613, 127)
    # results figure: the proposal rises 44 ms between the same two rates
    assert f["proposed_rise_ms"] == 44


def test_card_d_parts():
    """Card (d): -230.5 + 22.2 + 1.8 + 43.7 = -162.9 ms (the rounded parts add to -162.8)."""
    p = N["parts"]
    assert (p["cloud"], p["attest"], p["adapter"], p["route"]) == (-230.5, 22.2, 1.8, 43.7)
    assert p["net"] == -162.9
    assert p["rounded_sum"] == -162.8


def test_results_figure_curves():
    """Results figure (Figure 3): E2 means per arm at 0, 4.1, 10, 30, 50 and 100%, 20 replicates."""
    assert N["n_replicates"] == 20
    for arm, esperado in (
        ("baseline", {0.0: 1575, 4.1: 1613, 10.0: 1659, 30.0: 1740, 50.0: 1781, 100.0: 1839}),
        ("proposed", {0.0: 1590, 4.1: 1577, 10.0: 1560, 30.0: 1533, 50.0: 1513, 100.0: 1386}),
    ):
        d = C[arm]
        for pi, valor in esperado.items():
            assert round(d["mean"][d["pi"].index(pi)]) == valor, (arm, pi)
    # the chord (key "convexa", Equation 4) joins the end points of each curve
    for arm in ("baseline", "proposed"):
        d = C[arm]
        assert d["chord"][0] == d["mean"][0]
        assert d["chord"][-1] == d["mean"][-1]
    assert round(C["baseline"]["chord"][C["baseline"]["pi"].index(30.0)]) == 1654


def test_number_format_follows_the_language():
    """Decimal and thousands marks, percent spacing and minus sign per language."""
    en, pt = MB.TEXTOS["en"], MB.TEXTOS["pt-BR"]
    assert MB.numero(1577, 0, en) == "1,577"
    assert MB.numero(1577, 0, pt) == "1.577"
    assert MB.numero(-162.9, 1, en) == "\u2212162.9"
    assert MB.numero(-162.9, 1, pt) == "\u2212162,9"
    assert MB.pct(59, 0, en) == "59%"
    assert MB.pct(59, 0, pt) == "59\u00a0%"
    assert MB.pct(4.1, 1, MB.TEXTOS["es"]) == "4,1\u00a0%"
