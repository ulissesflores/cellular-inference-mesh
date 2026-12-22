# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Lock the numbers printed in the article (abstract, tables, results) to the frozen data.

Purpose
-------
Each assert compares a datum, rounded as the article rounds it, with the literal the article prints;
the section or table is named next to it. If the data change, the article must change with them.

Inputs
------
``analysis/resultados/sumario.json`` (E1 to E8, derived by ``analysis/analisar.py``),
``output/results.json`` (canonical 300-replicate run), the committed slope log and
``analysis/HIPOTESES-ANTES-DE-E2-E3.md``.

Outputs
-------
Pass or fail under pytest.

Usage
-----
::

    python -m pytest tests/test_paper_numbers.py

Status
------
Part of the test suite of the repository that the companion article (Codex Hash Research Report 2026-09) cites.

Author: Carlos Ulisses Flores (Codex Hash Research Laboratory), ORCID https://orcid.org/0000-0002-6034-7765. Repository: https://github.com/ulissesflores/cellular-inference-mesh
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "analysis" / "resultados"
S = json.loads((RES / "sumario.json").read_text(encoding="utf-8"))
R = json.loads((ROOT / "output" / "results.json").read_text(encoding="utf-8"))


def m(node: dict, nd: int, scale: float = 1.0) -> float:
    """Return the mean of a ``{mean, sd, ci95}`` node, scaled and rounded as printed.

    Parameters
    ----------
    node : dict
        Summary node.
    nd : int
        Decimal places.
    scale : float, optional
        Multiplier applied before rounding.

    Returns
    -------
    float
        Rounded mean.
    """
    return round(node["mean"] * scale, nd)


def ci(node: dict, nd: int) -> float:
    """Return the 95% half-width of a node, rounded as printed.

    Parameters
    ----------
    node : dict
        Summary node.
    nd : int
        Decimal places.

    Returns
    -------
    float
        Rounded half-width.
    """
    return round(node["ci95"], nd)


def test_reproduction_6_1():
    """Section 6.1: the canonical rerun and the numbers the report cited."""
    assert round(R["baseline__nominal"]["p99_ms"]["mean"], 1) == 1740.1
    assert round(R["proposed__nominal"]["p99_ms"]["mean"], 1) == 1576.0
    assert round(R["baseline__nominal"]["fallback_rate"]["mean"] * 100, 2) == 29.95
    assert round(R["proposed__nominal"]["fallback_rate"]["mean"] * 100, 2) == 4.10
    assert round(R["baseline__nominal"]["cost_usd"]["mean"], 4) == 0.0808
    assert round(R["proposed__nominal"]["cost_usd"]["mean"], 4) == 0.0041
    assert (
        round(
            R["baseline__nominal"]["cost_usd"]["mean"] / R["proposed__nominal"]["cost_usd"]["mean"],
            1,
        )
        == 19.7
    )
    assert round(R["baseline__partition"]["p99_ms"]["mean"], 1) == 1798.9
    assert round(R["proposed__partition"]["p99_ms"]["mean"], 1) == 1588.2
    assert round(R["baseline__burst"]["p99_ms"]["mean"]) == 164892
    assert round(R["proposed__burst"]["p99_ms"]["mean"]) == 297427
    assert all(v["n_replicas"] == 300 for v in R.values())
    assert (
        round(
            R["baseline__nominal"]["p99_ms"]["mean"] / R["proposed__nominal"]["p99_ms"]["mean"], 2
        )
        == 1.10
    )
    assert (
        round(R["proposed__burst"]["p99_ms"]["mean"] / R["baseline__burst"]["p99_ms"]["mean"], 1)
        == 1.8
    )  # "1.8 times worse with less fallback"


def test_table_2_branches_and_utilisation():
    """Table 2 and Section 6.2 (E1, 100 replicates per arm)."""
    b, p = S["E1_baseline"], S["E1_proposed"]
    assert (m(b["fb_obs"], 1, 100), m(p["fb_obs"], 1, 100)) == (30.0, 4.1)
    assert (m(b["p99_ms"], 0), m(p["p99_ms"], 0)) == (1740, 1577)
    assert (m(b["p99_edge"], 0), m(p["p99_edge"], 0)) == (1530, 1580)
    assert (m(b["p99_cloud"], 0), m(p["p99_cloud"], 0)) == (1839, 1394)
    assert (m(b["p50_edge"], 0), m(p["p50_edge"], 0)) == (1211, 1237)
    assert (m(b["p50_cloud"], 0), m(p["p50_cloud"], 0)) == (1439, 990)
    assert (m(b["rho_core"], 1, 100), m(p["rho_core"], 1, 100)) == (59.5, 73.9)
    assert (m(b["wait_ms_per_request"], 2), m(p["wait_ms_per_request"], 2)) == (0.10, 2.34)
    assert m(p["wait_ms_p99_request"], 0) == 68
    assert (m(b["little_w_s"], 3), m(p["little_w_s"], 3)) == (1.289, 1.237)
    # standard deviations between replicates printed in parentheses
    assert (round(b["p99_ms"]["sd"]), round(p["p99_ms"]["sd"])) == (5, 9)
    assert (round(b["p99_cloud"]["sd"]), round(p["p99_cloud"]["sd"])) == (9, 18)
    # branch gaps quoted in Section 6.2
    assert round(b["p99_cloud"]["mean"] - b["p99_edge"]["mean"]) == 309
    assert round(p["p99_edge"]["mean"] - p["p99_cloud"]["mean"]) == 186


def test_queue_6_3():
    """Section 6.3 (E4, 100 thousand cores): the queue adds 0.2 ms and 25 ms (1.6%)."""
    assert (m(S["E4_baseline"]["p99_ms"], 1), m(S["E4_proposed"]["p99_ms"], 1)) == (1740.1, 1551.5)
    assert round(S["E1_baseline"]["p99_ms"]["mean"], 1) == 1740.3
    assert round(S["E1_proposed"]["p99_ms"]["mean"], 1) == 1576.9
    assert round(S["E1_proposed"]["p99_ms"]["mean"] - S["E4_proposed"]["p99_ms"]["mean"]) == 25
    assert (
        round(
            (S["E1_proposed"]["p99_ms"]["mean"] - S["E4_proposed"]["p99_ms"]["mean"])
            / S["E1_proposed"]["p99_ms"]["mean"]
            * 100,
            1,
        )
        == 1.6
    )
    assert (
        round(S["E4_proposed"]["p99_edge"]["mean"]),
        round(S["E1_proposed"]["p99_edge"]["mean"]),
    ) == (1554, 1580)
    assert (
        round(S["E4_baseline"]["p99_edge"]["mean"]),
        round(S["E1_baseline"]["p99_edge"]["mean"]),
    ) == (1532, 1530)


def test_equation_5_utilisation():
    """Observation 3: rho(pi) with lambda=20, c=32, s_b=1.22 s, s_n=0.32 s."""

    def rho(pi: float, lam: float = 20.0) -> float:
        """Return the edge utilisation of Equation (5).

        Parameters
        ----------
        pi : float
            Fallback rate.
        lam : float, optional
            Arrival rate in commands per second.

        Returns
        -------
        float
            Utilisation of the 32 cores.
        """
        return lam / 32 * (1.22 - pi * (1.22 - 0.32))

    assert round(rho(0.30) * 100, 1) == 59.4
    assert round(rho(0.041) * 100, 1) == 73.9
    assert round(rho(0.0) * 100) == 76
    assert round(32 / (1.22 - 0.041 * 0.90), 1) == 27.0
    assert round(27.0 / 20 - 1, 2) == 0.35


def test_table_3_curves_6_4():
    """Table 3 and Section 6.4 (E2, 20 replicates per point)."""
    b, p = S["E2"]["baseline"], S["E2"]["proposed"]
    pts = ("0.0", "0.041", "0.1", "0.3", "0.5", "1.0")
    assert [m(b[k], 0) for k in pts] == [1575, 1613, 1659, 1740, 1781, 1839]
    assert [m(p[k], 0) for k in pts] == [1590, 1577, 1560, 1533, 1513, 1386]
    assert [round(b["convexa"][k]) for k in pts] == [1575, 1585, 1601, 1654, 1707, 1839]
    assert [round(p["convexa"][k]) for k in pts] == [1590, 1582, 1570, 1529, 1488, 1386]
    ex = S["E2_exata_E1"]
    assert [round(ex["baseline"][k]) for k in pts] == [1531, 1594, 1653, 1740, 1782, 1839]
    assert [round(ex["proposed"][k]) for k in pts] == [1577, 1574, 1570, 1554, 1532, 1397]
    # concavity of the baseline curve: first 4.1% add 38 ms, first 30% add 165 ms, 100% add 265 ms
    assert round(b["0.041"]["mean"] - b["0.0"]["mean"]) == 38
    assert round(b["0.3"]["mean"] - b["0.0"]["mean"]) == 165
    assert round(b["1.0"]["mean"] - b["0.0"]["mean"]) == 265
    # 30% -> 4.1% falls 127 ms = 77% of 165 ms, 7.3% of 1740 ms, ratio 1.079, 25 times the 5 ms spread
    fall = b["0.3"]["mean"] - b["0.041"]["mean"]
    assert round(fall) == 127
    assert round(fall / (b["0.3"]["mean"] - b["0.0"]["mean"]) * 100) == 77
    assert round(fall / b["0.3"]["mean"] * 100, 1) == 7.3
    assert round(b["0.3"]["mean"] / b["0.041"]["mean"], 3) == 1.079
    assert round(fall / 5) == 25
    # proposed: 30% -> 4.1% raises p99 by 44 ms (2.8%)
    assert round(p["0.041"]["mean"] - p["0.3"]["mean"]) == 44
    assert round((p["0.041"]["mean"] - p["0.3"]["mean"]) / p["0.3"]["mean"] * 100, 1) == 2.8
    # chord error against the simulated baseline
    assert round(b["0.3"]["mean"] - b["convexa"]["0.3"]) == 86
    assert round((b["0.3"]["mean"] - b["convexa"]["0.3"]) / b["0.3"]["mean"] * 100, 1) == 4.9
    assert round(b["0.5"]["mean"] - b["convexa"]["0.5"]) == 74
    assert round((b["0.5"]["mean"] - b["convexa"]["0.5"]) / b["0.5"]["mean"] * 100, 1) == 4.2
    # at 4.1% the chord error is the lower bound of the "2% to 7%" in the abstract: 27 ms (1.7%)
    assert round(b["0.041"]["mean"] - b["convexa"]["0.041"]) == 27
    assert round((b["0.041"]["mean"] - b["convexa"]["0.041"]) / b["0.041"]["mean"] * 100, 1) == 1.7
    chord_e1 = S["E1_baseline"]["convexa_B2"]
    assert round(chord_e1) == 1623
    assert round(b["0.3"]["mean"] - chord_e1) == 117
    assert round((b["0.3"]["mean"] - chord_e1) / b["0.3"]["mean"] * 100, 1) == 6.7
    # utilisation at 0% fallback (76%) and the exact-mixture misses at 4.1% and 0%
    assert round(S["E2_rho"]["baseline"]["0.0"] * 100) == 76
    assert round(ex["baseline"]["0.041"] - b["0.041"]["mean"]) == -18  # 1594 vs 1613
    assert round(ex["baseline"]["0.0"] - b["0.0"]["mean"]) == -44  # 1531 vs 1575


def test_slopes_equation_3():
    """Section 6.4: Equation (3) against finite differences, from the committed log."""
    log = (RES / "inclinacoes_e_estimador.log").read_text(encoding="utf-8")
    assert "baseline  pi=0.041  Eq.(3)=  12.70  dif.finita=  13.00" in log
    assert "baseline  pi=0.300  Eq.(3)=   2.76  dif.finita=   2.49" in log
    assert "proposed  pi=0.041  Eq.(3)=  -0.68  dif.finita=  -0.56" in log
    assert "proposed  pi=0.300  Eq.(3)=  -0.92  dif.finita=  -1.02" in log
    assert "baseline  corda (E1b) = 3.08" in log
    assert "proposed  corda (E1b) = -1.79" in log
    assert "R6 media 0.11 max 0.87 ms" in log  # Section 7: percentile estimator
    b = S["E2"]["baseline"]
    chord = (b["1.0"]["mean"] - b["0.0"]["mean"]) / 100
    assert round(chord, 2) == 2.65
    p = S["E2"]["proposed"]
    assert round((p["1.0"]["mean"] - p["0.0"]["mean"]) / 100, 1) == -2.0
    # Section 6.4 (8 to 11 ms per point), 6.6 (45 times), Table 6 (cost per command), Section 7 (365 ms)
    for lo, hi in (("0.02", "0.1"), ("0.02", "0.041")):  # 2% to 10% and 2% to 4.1%
        slope = (b[hi]["mean"] - b[lo]["mean"]) / ((float(hi) - float(lo)) * 100)
        assert 8 <= slope <= 11, (lo, hi, slope)
    assert 43 <= 87 / 2.0 and 87 / 1.8 <= 49  # "about 45 times": 87 ms per point against 1.8 to 2.0
    n_cmd = 1800 * 20  # commands per 1,800 s replicate at 20 commands/s
    assert round(R["baseline__nominal"]["cost_usd"]["mean"] / n_cmd * 1e6, 1) == 2.2
    assert round(R["proposed__nominal"]["cost_usd"]["mean"] / n_cmd * 1e7, 1) == 1.1
    assert round(1740 / 4.77) == 365


def test_table_4_factorial_and_shares():
    """Table 4, Section 6.5 and the Shapley values."""
    f, e5 = S["fatorial"], S["E5"]
    assert (m(f["b30"], 1), ci(f["b30"], 1)) == (1739.5, 2.4)
    assert (m(f["b041"], 1), ci(f["b041"], 1)) == (1612.7, 4.8)
    assert (m(f["p30"], 1), ci(f["p30"], 1)) == (1533.0, 1.3)
    assert (m(f["p041"], 1), ci(f["p041"], 1)) == (1576.7, 4.6)
    assert (m(f["rota_no_baseline"], 1), ci(f["rota_no_baseline"], 1)) == (-126.8, 5.9)
    assert (m(f["rota_no_proposed"], 1), ci(f["rota_no_proposed"], 1)) == (43.7, 4.6)
    assert (m(f["braco_em_p30"], 1), ci(f["braco_em_p30"], 1)) == (-206.5, 2.9)
    assert (m(f["braco_em_p041"], 1), ci(f["braco_em_p041"], 1)) == (-36.1, 7.2)
    assert (m(f["total"], 1), ci(f["total"], 1)) == (-162.9, 5.6)
    assert (m(e5["0.3"]["nuvem_especulativa"], 1), ci(e5["0.3"]["nuvem_especulativa"], 1)) == (
        -230.5,
        2.4,
    )
    assert (m(e5["0.041"]["nuvem_especulativa"], 1), ci(e5["0.041"]["nuvem_especulativa"], 1)) == (
        -59.6,
        7.4,
    )
    assert (m(e5["0.3"]["atestacao"], 1), ci(e5["0.3"]["atestacao"], 1)) == (22.2, 2.3)
    assert (m(e5["0.041"]["atestacao"], 1), ci(e5["0.041"]["atestacao"], 1)) == (23.6, 6.3)
    assert (m(e5["0.3"]["lora"], 1), ci(e5["0.3"]["lora"], 1)) == (1.8, 2.1)
    assert (m(e5["0.041"]["lora"], 1), ci(e5["0.041"]["lora"], 1)) == (-0.1, 5.3)
    # the four shares of the 163 ms net difference: -230.5 + 22.2 + 1.8 + 43.7 = -162.8 (rounded parts), -162.9 unrounded
    parts = [
        e5["0.3"]["nuvem_especulativa"]["mean"],
        e5["0.3"]["atestacao"]["mean"],
        e5["0.3"]["lora"]["mean"],
        f["rota_no_proposed"]["mean"],
    ]
    assert round(sum(round(x, 1) for x in parts), 1) == -162.8
    assert round(sum(parts), 1) == round(f["total"]["mean"], 1) == -162.9
    assert (m(f["shapley_braco"], 1), ci(f["shapley_braco"], 1)) == (-121.3, 4.0)
    assert (m(f["shapley_rota"], 1), ci(f["shapley_rota"], 1)) == (-41.6, 3.6)
    # E7 (direct speculative share), E6 (drafter cost), E8 (faster edge)
    e7 = S["E7"]
    assert (
        m(e7["0.3"]["especulativa_com_atestacao"], 1),
        ci(e7["0.3"]["especulativa_com_atestacao"], 1),
    ) == (-229.6, 3.1)
    assert (
        m(e7["0.041"]["especulativa_com_atestacao"], 1),
        ci(e7["0.041"]["especulativa_com_atestacao"], 1),
    ) == (-58.9, 5.0)
    assert (
        m(e7["0.3"]["atestacao_e_adaptador"], 1),
        ci(e7["0.3"]["atestacao_e_adaptador"], 1),
    ) == (23.0, 3.6)
    assert (
        m(e7["0.041"]["atestacao_e_adaptador"], 1),
        ci(e7["0.041"]["atestacao_e_adaptador"], 1),
    ) == (22.8, 6.0)
    e6 = S["E6"]
    assert (m(e6["0.3"]["delta"], 1), ci(e6["0.3"]["delta"], 1)) == (12.6, 1.1)
    assert (m(e6["0.041"]["delta"], 1), ci(e6["0.041"]["delta"], 1)) == (1.3, 0.3)
    assert round(e5["0.3"]["nuvem_especulativa"]["mean"] + e6["0.3"]["delta"]["mean"]) == -218
    e8 = S["E8"]
    assert (m(e8["0.041"]["delta"], 0), ci(e8["0.041"]["delta"], 0)) == (-327, 5)
    assert (m(e8["0.3"]["delta"], 0), ci(e8["0.3"]["delta"], 0)) == (-222, 2)
    cor = S["correlacoes"].values()
    assert (round(min(cor), 2), round(max(cor), 2)) == (-0.24, 0.15)


def test_table_5_stress_6_6():
    """Table 5 and Section 6.6 (E3, 10 replicates per point; E1 at the canonical load)."""
    e3 = S["E3"]
    rows = {
        ("2.4", "0.041"): (1949, 75, 88.7, 27),
        ("2.4", "0.3"): (1544, 3, 71.2, 1.3),
        ("2.6", "0.041"): (3813, 630, 96.3, 158),
        ("2.6", "0.1"): (2274, 133, 91.7, 49),
        ("2.6", "0.3"): (1571, 7, 76.9, 3.9),
        ("2.8", "0.041"): (71075, 6768, 99.9, 12165),
        ("2.8", "0.3"): (1655, 11, 83.1, 10),
    }
    for (lam, p), (p99, half, rho, wait) in rows.items():
        node = e3[f"{lam}|{p}"]
        assert round(node["p99"]["mean"]) == p99, (lam, p)
        assert round(node["p99"]["ci95"]) == half, (lam, p)
        assert round(node["rho"] * 100, 1) == rho, (lam, p)
        assert round(node["wait"], 1 if wait < 10 else 0) == wait, (lam, p)
    assert round(e3["2.8|0.041"]["wait"]) > 12000  # "the mean wait exceeds 12 s"
    slope = (e3["2.6|0.041"]["p99"]["mean"] - e3["2.6|0.3"]["p99"]["mean"]) / 25.9
    assert round(slope) == 87
    assert round(1.22 - 0.32, 2) == 0.90
    assert (
        round(S["E1_proposed"]["p99_ms"]["mean"]) == 1577
        and round(S["E1_proposed"]["wait_ms_per_request"]["mean"], 1) == 2.3
    )


def test_abstract_ratios():
    """Abstract and Section 3.1: ratios and factors printed in prose."""
    assert round(0.2995 / 0.041, 1) == 7.3
    assert (
        round(math.log(1) + (1 - 0.7**5) / ((1 - 0.7) * (0 * 4 + 1)), 2) == 2.77
    )  # Leviathan factor, c=0, gamma=4 -> "about 2.8"
    assert round((1 - 0.7**5) / ((1 - 0.7) * (0.10 * 4 + 1)), 2) == 1.98  # c=0.10
    assert (
        round(0.6 and (1 - 0.6) ** 5 * (1 + 5 * 0.6) * 100, 2) == 4.10
    )  # beta(2,5) tail above 0.6


def test_hypotheses_file_sealed():
    """The a priori hypotheses file keeps the SHA-256 printed in the article's Technical Note."""
    digest = hashlib.sha256(
        (ROOT / "analysis" / "HIPOTESES-ANTES-DE-E2-E3.md").read_bytes()
    ).hexdigest()
    assert digest == "ff83d80f6b427109441b6a261a0456996867c9b12a815ba606de819a8d56f078"


def test_replicate_counts():
    """Table 1: replicates per experiment."""
    assert S["E1_baseline"]["p99_ms"]["n"] == S["E1_proposed"]["p99_ms"]["n"] == 100
    assert S["E4_baseline"]["p99_ms"]["n"] == 20
    assert S["E2"]["baseline"]["0.3"]["n"] == 20
    assert S["E3"]["2.6|0.041"]["p99"]["n"] == 10
    assert S["E5"]["0.3"]["atestacao"]["n"] == 20


if __name__ == "__main__":
    pytest.main([__file__])
