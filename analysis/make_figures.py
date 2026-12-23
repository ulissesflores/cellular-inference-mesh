# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Draw the five figures of the companion article from the sealed analysis results.

Purpose
-------
Every figure of the article (Codex Hash Research Report 2026-09) is drawn here, in the
language of the edition, from files that the sealed run regenerates (``sumario.json`` byte for byte, the experiment files value by value). No number
is typed: each value is read from ``analysis/resultados/sumario.json`` or ``E1b.json``.

Claim map ("no figure without a claim")
---------------------------------------
- ``fig1_fluxo_da_malha``: the simulated path of one command (Section 3.1). Only stages that
  hold one of the 32 edge cores can queue; the cloud branch holds no core, so the fallback
  rate ``pi`` changes the edge load (Equation 5) as well as the mixture (Equation 1).
- ``fig2_cauda_por_ramo``: per-branch tails at the canonical point (Section 6.2). In the
  baseline the cloud branch is slower than the edge branch; in the proposal it is faster.
- ``fig3_p99_vs_contingencia``: p99 against the fallback rate, per arm, with the chord of
  Equation 4 (Section 6.4). The baseline curve is concave, not flat.
- ``fig4_fatorial_e_parcelas``: (a) the 2x2 cells, where the interaction dominates;
  (b) the -162.9 ms between the two canonical cells split into the four parts of Section 6.5
  (speculative cloud, attestation, language adapter, fallback within the proposal).
- ``fig5_estresse``: p99 against the fallback rate under four loads (Section 6.6). Under real
  saturation, lowering the fallback rate raises the p99.

Inputs
------
- ``analysis/resultados/sumario.json`` (committed, sealed).
- ``analysis/resultados/E1b.json`` (28 MB, not committed; ``python run_all.py --full`` or
  ``python analysis/experimentos.py E1b`` regenerates it). Only figure 2 needs it.
- ``CIM_RESULTS_DIR`` (optional environment variable): folder that holds the two files.

Outputs
-------
``<out>/<name>.svg`` and ``<out>/<name>.pdf`` for the five names above: vector, transparent
background, text converted to outlines, labels in the language of the edition.

Usage
-----
``python analysis/make_figures.py --lang en --out analysis/figures/en``
``python analysis/make_figures.py --lang pt-BR --out analysis/figures/pt-BR``

Status
------
Presentation only (post hoc drawing of registered results); no statistic is computed here
beyond reading means and 95 % half-widths already stored in ``sumario.json``.

Author
------
Carlos Ulisses Flores (Codex Hash Research Laboratory), ORCID https://orcid.org/0000-0002-6034-7765.
Repository: https://github.com/ulissesflores/cellular-inference-mesh
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402
from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

# Okabe-Ito palette (colour-blind safe); the same arm keeps the same colour in every figure.
C = {"baseline": "#0072B2", "proposed": "#D55E00", "edge": "#009E73", "cloud": "#CC79A7"}
INK = "#222222"
MUTED = "#6B6B6B"
CORE_FILL = "#E8F1F8"

TEXT = {
    "pt-BR": {
        "p": "Taxa de contingência à nuvem (%)",
        "y": "p99 da latência (ms)",
        "base": "linha de base",
        "prop": "proposta",
        "conv": "corda (Equação 4)",
        "can": "ponto canônico",
        "sf": "Fração dos comandos acima de x",
        "x": "Latência (ms)",
        "edge": "borda",
        "cloud": "nuvem",
        "tail": "cauda de 1 %",
        "lam": "comandos/s por veículo",
        "rho": "ρ",
        "g30": "30 %",
        "g04": "4,1 %",
        "pa": "(a) quatro células",
        "pb": "(b) parcelas da diferença entre as células canônicas",
        "w_start": "linha de base, 30 %",
        "w_spec": "nuvem especulativa",
        "w_att": "atestação",
        "w_lora": "adaptador de idioma",
        "w_route": "contingência 30 → 4,1 %",
        "w_end": "proposta, 4,1 %",
        "w_total": "total",
        # schematic
        "s_src": "10 AGV, chegadas\nde Poisson, 2 por\nsegundo cada um\n(λ = 20 comandos/s)",
        "s_att": "atestação 2 de 3\nsó na proposta,\ncarga ≥ 100 kg;\n~40 ms, sem núcleo",
        "s_asr": "reconhecimento de fala\nlognormal, média 200 ms",
        "s_pre": "preenchimento local\nlognormal, média 120 ms\n(+5 ms se falta adaptador)",
        "s_gate": "π",
        "s_gate_lab": "contingência π\nbase: 30 %\nproposta: 4,10 %",
        "s_edge": "geração na borda\n50 tokens, gama de média 18 ms cada",
        "s_cloud": "geração na nuvem\nrede ~80 ms\n1º token ~300 ms\n50 passos de ~15 ms\n(proposta: decodificação\nespeculativa)",
        "s_mix": "latência total = mistura dos dois ramos (Equação 1)\n$F(x;\\mathrm{\\pi}) = (1-\\mathrm{\\pi})\\,F_b(x) + \\mathrm{\\pi}\\,F_n(x)$,   p99 $= Q(0{,}99;\\mathrm{\\pi})$ (Equação 2)",
        "s_pool": "tempo de núcleo por comando:\n$s_b$ = 1,22 s (borda), $s_n$ = 0,32 s (nuvem)\nutilização: $\\mathrm{\\rho}(\\mathrm{\\pi}) = (\\mathrm{\\lambda}/c)\\,[s_b - \\mathrm{\\pi}\\,(s_b - s_n)]$ (Equação 5)",
        "s_core": "ocupa um dos 32 núcleos da borda (fila FIFO)",
        "s_nocore": "não ocupa núcleo, sem fila",
        "s_yes": "1 − π",
        "s_no": "π",
    },
    "en": {
        "p": "Cloud fallback rate (%)",
        "y": "p99 latency (ms)",
        "base": "baseline",
        "prop": "proposed",
        "conv": "chord (Equation 4)",
        "can": "canonical point",
        "sf": "Fraction of commands above x",
        "x": "Latency (ms)",
        "edge": "edge",
        "cloud": "cloud",
        "tail": "1% tail",
        "lam": "commands/s per vehicle",
        "rho": "ρ",
        "g30": "30%",
        "g04": "4.1%",
        "pa": "(a) four cells",
        "pb": "(b) parts of the difference between the canonical cells",
        "w_start": "baseline, 30%",
        "w_spec": "speculative cloud",
        "w_att": "attestation",
        "w_lora": "language adapter",
        "w_route": "fallback 30 → 4.1%",
        "w_end": "proposed, 4.1%",
        "w_total": "total",
        "s_src": "10 AGVs, Poisson\narrivals, 2 per\nsecond each\n(λ = 20 commands/s)",
        "s_att": "2-of-3 attestation\nproposed arm only,\npayload ≥ 100 kg;\n~40 ms, no core",
        "s_asr": "speech recognition\nlognormal, mean 200 ms",
        "s_pre": "local prefill\nlognormal, mean 120 ms\n(+5 ms on adapter miss)",
        "s_gate": "π",
        "s_gate_lab": "fallback π\nbaseline: 30%\nproposed: 4.10%",
        "s_edge": "edge generation\n50 tokens, gamma with mean 18 ms each",
        "s_cloud": "cloud generation\nnetwork ~80 ms\nfirst token ~300 ms\n50 steps of ~15 ms\n(proposed: speculative\ndecoding)",
        "s_mix": "total latency = mixture of the two branches (Equation 1)\n$F(x;\\mathrm{\\pi}) = (1-\\mathrm{\\pi})\\,F_b(x) + \\mathrm{\\pi}\\,F_n(x)$,   p99 $= Q(0.99;\\mathrm{\\pi})$ (Equation 2)",
        "s_pool": "core time per command:\n$s_b$ = 1.22 s (edge), $s_n$ = 0.32 s (cloud)\nutilization: $\\mathrm{\\rho}(\\mathrm{\\pi}) = (\\mathrm{\\lambda}/c)\\,[s_b - \\mathrm{\\pi}\\,(s_b - s_n)]$ (Equation 5)",
        "s_core": "holds one of the 32 edge cores (FIFO queue)",
        "s_nocore": "holds no core, no queue",
        "s_yes": "1 − π",
        "s_no": "π",
    },
}


def fmt(lang: str, x: float, nd: int = 0) -> str:
    """Format a number with the decimal and thousands marks of the edition.

    Parameters
    ----------
    lang : str
        ``"pt-BR"`` (``1.740,5``) or ``"en"`` (``1,740.5``).
    x : float
        Value to format.
    nd : int
        Number of decimal places.

    Returns
    -------
    str
        The formatted number, with a true minus sign for negative values.
    """
    s = f"{x:,.{nd}f}"
    if lang == "pt-BR":
        s = s.replace(",", "\0").replace(".", ",").replace("\0", ".")
    return s.replace("-", "−")


def setup_style() -> None:
    """Fix the matplotlib style so that the vector output is reproducible.

    Returns
    -------
    None
        Updates ``matplotlib.rcParams`` in place.
    """
    matplotlib.rcParams.update(
        {
            "savefig.transparent": True,
            "svg.fonttype": "path",
            "svg.hashsalt": "cellular-inference-mesh",
            "pdf.fonttype": 42,
            "font.family": "serif",
            "font.size": 9.5,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": INK,
            "axes.labelcolor": INK,
            "xtick.color": INK,
            "ytick.color": INK,
            "text.color": INK,
            "legend.frameon": False,
            "mathtext.fontset": "dejavuserif",
        }
    )


def save(fig: plt.Figure, out: Path, name: str) -> None:
    """Write one figure as SVG and PDF without timestamps.

    Parameters
    ----------
    fig : matplotlib.figure.Figure
        Figure to write (closed afterwards).
    out : pathlib.Path
        Output folder.
    name : str
        File stem.

    Returns
    -------
    None
        Writes ``<out>/<name>.svg`` and ``<out>/<name>.pdf``.
    """
    kw = {"bbox_inches": "tight", "pad_inches": 0.04}
    fig.savefig(out / f"{name}.svg", metadata={"Date": None}, **kw)
    fig.savefig(out / f"{name}.pdf", metadata={"CreationDate": None, "ModDate": None}, **kw)
    plt.close(fig)


def thousands_axis(ax: plt.Axes, lang: str, axis: str = "y") -> None:
    """Use the thousands mark of the edition on one axis.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Axes to change.
    lang : str
        Edition language.
    axis : str
        ``"x"`` or ``"y"``.

    Returns
    -------
    None
        Sets the major formatter of the axis.
    """
    f = FuncFormatter(lambda v, _: fmt(lang, v))
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(f)


def box(ax, x, y, w, h, text, *, fill="white", edge=INK, size=8.0, lw=0.8, ls="-"):
    """Draw a rounded box with centred text (schematic helper).

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Axes in data units 0-100 x 0-100.
    x, y, w, h : float
        Lower-left corner, width and height.
    text : str
        Label (may contain line breaks).
    fill, edge : str
        Face and edge colours.
    size : float
        Font size in points.
    lw : float
        Edge line width.
    ls : str
        Edge line style.

    Returns
    -------
    tuple of float
        Centre ``(cx, cy)`` of the box.
    """
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.4,rounding_size=1.2",
            fc=fill,
            ec=edge,
            lw=lw,
            ls=ls,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size, linespacing=1.25)
    return x + w / 2, y + h / 2


def arrow(ax, p, q, label=None, color=INK, off=(0.0, 1.5)):
    """Draw an arrow from ``p`` to ``q`` with an optional label at its midpoint.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Target axes.
    p, q : tuple of float
        Start and end points.
    label : str, optional
        Text placed at the midpoint plus ``off``.
    color : str
        Arrow colour.
    off : tuple of float
        Label offset.

    Returns
    -------
    None
        Adds the arrow patch.
    """
    ax.add_patch(
        FancyArrowPatch(
            p, q, arrowstyle="-|>", mutation_scale=8, lw=0.9, color=color, shrinkA=0, shrinkB=0
        )
    )
    if label:
        ax.text(
            (p[0] + q[0]) / 2 + off[0],
            (p[1] + q[1]) / 2 + off[1],
            label,
            ha="center",
            va="bottom",
            fontsize=8,
            color=color,
        )


def fig_flow(T: dict, out: Path) -> None:
    """Figure 1: path of one command through the simulated mesh.

    Parameters
    ----------
    T : dict
        Labels of the edition.
    out : pathlib.Path
        Output folder.

    Returns
    -------
    None
        Writes ``fig1_fluxo_da_malha``.
    """
    fig = plt.figure(figsize=(6.5, 4.4))
    ax = fig.add_axes((0, 0, 1, 1))  # whole canvas: box widths below are in % of 6.5 in
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fs = 8.0
    # the stages that hold one of the 32 edge cores share one FIFO queue
    ax.add_patch(
        FancyBboxPatch(
            (27, 36.5),
            44,
            60,
            boxstyle="round,pad=0.6,rounding_size=2",
            fc=CORE_FILL,
            ec=C["baseline"],
            lw=0.8,
            ls=(0, (4, 2)),
        )
    )
    ax.text(
        49,
        93.6,
        T["s_core"],
        ha="center",
        va="center",
        fontsize=fs,
        color=C["baseline"],
        style="italic",
    )
    src = box(ax, 0.4, 77, 23, 18, T["s_src"], size=8.0)
    att = box(
        ax, 0.4, 50, 23, 18, T["s_att"], fill="#FFF6E5", edge="#B07A00", ls=(0, (3, 2)), size=8.0
    )
    asr = box(ax, 31, 80, 36, 9, T["s_asr"], size=fs)
    pre = box(ax, 31, 63, 36, 12, T["s_pre"], size=fs)
    arrow(ax, (src[0], 76.4), (src[0], 68.6))
    arrow(ax, (24.2, att[1] + 3), (30.4, asr[1]))
    arrow(ax, (pre[0], 79.4), (pre[0], 75.6))
    gx, gy = 49, 55.5
    ax.add_patch(
        plt.Polygon(
            [(gx, gy + 4.2), (gx + 4.6, gy), (gx, gy - 4.2), (gx - 4.6, gy)],
            closed=True,
            fc="white",
            ec=INK,
            lw=0.8,
        )
    )
    ax.text(gx, gy, T["s_gate"], ha="center", va="center", fontsize=9)
    ax.text(
        29.3,
        gy,
        T["s_gate_lab"],
        ha="left",
        va="center",
        fontsize=8.0,
        color=MUTED,
        linespacing=1.2,
    )
    arrow(ax, (pre[0], 62.4), (gx, gy + 4.2))
    box(ax, 30, 39.5, 38, 7.5, T["s_edge"], edge=C["edge"], lw=1.1, size=8.0)
    cloud = box(ax, 75.2, 45.5, 23.8, 21, T["s_cloud"], edge=C["cloud"], lw=1.1, size=7.8)
    arrow(ax, (gx, gy - 4.2), (gx, 47.6), color=C["edge"])
    ax.text(gx + 1.2, 49.1, T["s_yes"], ha="left", va="center", fontsize=8.2, color=C["edge"])
    arrow(ax, (gx + 4.6, gy), (75.9, gy), color=C["cloud"])
    ax.text(64, gy + 1.0, T["s_no"], ha="center", va="bottom", fontsize=8.2, color=C["cloud"])
    ax.text(
        cloud[0],
        69.4,
        T["s_nocore"],
        ha="center",
        va="center",
        fontsize=8.0,
        color=C["cloud"],
        style="italic",
    )
    ax.text(
        56,
        26.5,
        T["s_pool"],
        ha="center",
        va="center",
        fontsize=8.0,
        color=C["baseline"],
        linespacing=1.35,
    )
    box(ax, 12, 3, 76, 12, T["s_mix"], fill="#F4F4F4", size=8.2)
    arrow(ax, (33.5, 38.9), (33.5, 15.6), color=C["edge"])
    arrow(ax, (cloud[0], 44.9), (79, 15.6), color=C["cloud"])
    save(fig, out, "fig1_fluxo_da_malha")


def fig_tails(T: dict, lang: str, E1b: list, out: Path) -> None:
    """Figure 2: survival function of the latency per arm and branch.

    Parameters
    ----------
    T : dict
        Labels of the edition.
    lang : str
        Edition language.
    E1b : list of dict
        Replicas with individual latencies (``lat_edge``, ``lat_cloud``).
    out : pathlib.Path
        Output folder.

    Returns
    -------
    None
        Writes ``fig2_cauda_por_ramo``.
    """
    fig, ax = plt.subplots(figsize=(4.3, 2.5))
    for arm in ("baseline", "proposed"):
        rows = [r for r in E1b if r["arm"] == arm and "lat_edge" in r]
        for br, key in (("edge", "lat_edge"), ("cloud", "lat_cloud")):
            v = np.sort(np.concatenate([r[key] for r in rows]))
            sf = 1 - np.arange(1, len(v) + 1) / len(v)
            idx = np.unique(np.linspace(0, len(v) - 2, 1500).astype(int))
            lab = f"{T['base'] if arm == 'baseline' else T['prop']}, {T[br]}"
            # four distinct dash patterns: the series do not depend on colour alone
            ls = {
                ("baseline", "edge"): "-",
                ("proposed", "edge"): (0, (5, 2)),
                ("baseline", "cloud"): (0, (1, 1.5)),
                ("proposed", "cloud"): (0, (6, 2, 1.5, 2)),
            }[(arm, br)]
            ax.semilogy(v[idx], sf[idx], color=C[arm], ls=ls, lw=1.5, label=lab)
    ax.axhline(0.01, color=MUTED, lw=0.8, ls="--")
    ax.text(1010, 0.0118, T["tail"], fontsize=8.5, color=MUTED)
    ax.set_xlim(1000, 2200)
    ax.set_ylim(1e-4, 1)
    # plain decimals instead of superscript powers, which print below 8 pt
    ax.yaxis.set_major_locator(FixedLocator([1e-4, 1e-3, 1e-2, 1e-1, 1]))
    ax.yaxis.set_major_formatter(
        FuncFormatter(lambda v, _: fmt(lang, v, max(0, round(-np.log10(v)))))
    )
    ax.yaxis.set_minor_formatter(NullFormatter())
    thousands_axis(ax, lang, "x")
    ax.set_xlabel(T["x"])
    ax.set_ylabel(T["sf"])
    ax.legend(fontsize=8.5, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False)
    save(fig, out, "fig2_cauda_por_ramo")


def fig_p99_vs_pi(T: dict, lang: str, S: dict, out: Path) -> None:
    """Figure 3: p99 against the fallback rate, with the chord of Equation 4.

    Parameters
    ----------
    T : dict
        Labels of the edition.
    lang : str
        Edition language.
    S : dict
        ``sumario.json``.
    out : pathlib.Path
        Output folder.

    Returns
    -------
    None
        Writes ``fig3_p99_vs_contingencia``.
    """
    fig, ax = plt.subplots(figsize=(4.3, 2.5))
    for arm, lab in (("baseline", T["base"]), ("proposed", T["prop"])):
        ps = sorted(float(k) for k in S["E2"][arm] if k != "convexa")
        m = [S["E2"][arm][str(p)]["mean"] for p in ps]
        e = [S["E2"][arm][str(p)]["ci95"] for p in ps]
        ax.errorbar(
            [100 * x for x in ps],
            m,
            yerr=e,
            color=C[arm],
            marker="o" if arm == "baseline" else "s",
            ms=3.2,
            lw=1.4,
            capsize=2,
            label=lab,
        )
        ax.plot(
            [100 * x for x in ps],
            [S["E2"][arm]["convexa"][str(p)] for p in ps],
            color=C[arm],
            ls="--",
            lw=0.9,
            alpha=0.85,
        )
    ax.plot([], [], color=MUTED, ls="--", lw=0.9, label=T["conv"])
    pc = {"baseline": 0.30, "proposed": 0.041}
    for arm, p in pc.items():
        ax.scatter(
            [100 * p],
            [S["E2"][arm][str(p)]["mean"]],
            s=70,
            facecolors="none",
            edgecolors=INK,
            zorder=5,
            lw=0.9,
        )
    ax.scatter([], [], s=70, facecolors="none", edgecolors=INK, lw=0.9, label=T["can"])
    thousands_axis(ax, lang)
    ax.set_xlabel(T["p"])
    ax.set_ylabel(T["y"])
    ax.legend(fontsize=8.5, loc="center right", bbox_to_anchor=(1.0, 0.49))
    save(fig, out, "fig3_p99_vs_contingencia")


def fig_factorial(T: dict, lang: str, S: dict, out: Path) -> None:
    """Figure 4: the four cells (a) and the four parts of their difference (b).

    Parameters
    ----------
    T : dict
        Labels of the edition.
    lang : str
        Edition language.
    S : dict
        ``sumario.json``; uses ``fatorial`` and ``E5["0.3"]``.
    out : pathlib.Path
        Output folder.

    Returns
    -------
    None
        Writes ``fig4_fatorial_e_parcelas``.

    Raises
    ------
    AssertionError
        If the four parts do not add up to the difference between the canonical cells
        (tolerance 0.01 ms), which would mean the waterfall misrepresents the data.
    """
    F, E5 = S["fatorial"], S["E5"]["0.3"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.5, 2.9), gridspec_kw={"width_ratios": [1.2, 1.5]})
    vals = {
        ("baseline", 0): F["b30"],
        ("proposed", 0): F["p30"],
        ("baseline", 1): F["b041"],
        ("proposed", 1): F["p041"],
    }
    for arm, off, lab, mk in (
        ("baseline", -0.05, T["base"], "o"),
        ("proposed", 0.05, T["prop"], "s"),
    ):
        xs = [off, 1 + off]
        ys = [vals[(arm, 0)]["mean"], vals[(arm, 1)]["mean"]]
        a.errorbar(
            xs,
            ys,
            yerr=[vals[(arm, 0)]["ci95"], vals[(arm, 1)]["ci95"]],
            fmt=mk,
            color=C[arm],
            ms=6,
            capsize=3,
            label=lab,
        )
        a.plot(xs, ys, color=C[arm], lw=1.2)
        for x, y in zip(xs, ys):
            right = arm == "proposed"
            a.annotate(
                fmt(lang, y),
                (x, y),
                xytext=(8 if right else -8, 0),
                textcoords="offset points",
                ha="left" if right else "right",
                va="center",
                fontsize=8.4,
            )
    a.set_xlim(-0.8, 1.8)
    a.set_ylim(1500, 1775)
    a.set_xticks([0, 1])
    a.set_xticklabels([T["g30"], T["g04"]])
    thousands_axis(a, lang)
    a.set_xlabel(T["p"])
    a.set_ylabel(T["y"])
    a.set_title(T["pa"], fontsize=9, loc="left")
    a.legend(
        fontsize=8.4,
        loc="upper center",
        bbox_to_anchor=(0.42, -0.26),
        ncol=2,
        frameon=False,
        handletextpad=0.3,
        columnspacing=1.0,
    )

    start, end = F["b30"]["mean"], F["p041"]["mean"]
    parts = [
        (T["w_spec"], E5["nuvem_especulativa"]),
        (T["w_att"], E5["atestacao"]),
        (T["w_lora"], E5["lora"]),
        (T["w_route"], F["rota_no_proposed"]),
    ]
    total = sum(p["mean"] for _, p in parts)
    assert abs(start + total - end) < 0.01, (start, total, end)
    assert abs(total - F["total"]["mean"]) < 0.01, (total, F["total"]["mean"])
    # horizontal waterfall, read top to bottom: start cell, four parts, end cell
    n = len(parts) + 1
    level = start
    b.plot([start, start], [-0.32, 0.32], color=C["baseline"], lw=2.4)
    b.annotate(
        fmt(lang, start),
        (start, 0),
        xytext=(5, 0),
        textcoords="offset points",
        ha="left",
        va="center",
        fontsize=8.4,
    )
    for i, (lab, p) in enumerate(parts, start=1):
        d = p["mean"]
        col = "#3C8D5A" if d < 0 else "#B5482C"
        b.barh(i, d, left=level, height=0.56, color=col, alpha=0.9, lw=0)
        b.errorbar(level + d, i, xerr=p["ci95"], color=INK, capsize=2.2, lw=0.8)
        b.plot([level, level], [i - 1 + 0.32, i - 0.28], color=MUTED, lw=0.6, ls=":")
        txt = ("+" if d > 0 else "") + fmt(lang, d, 1)
        if d > 0:  # rise: label right of the bar end
            b.annotate(
                txt,
                (level + d, i),
                xytext=(7, 0),
                textcoords="offset points",
                ha="left",
                va="center",
                fontsize=8.4,
                color=col,
            )
        else:  # fall: label inside the bar, which is long enough to hold it
            b.text(level + d / 2, i, txt, ha="center", va="center", fontsize=8.4, color="white")
        level += d
    b.plot([level, level], [n - 1 + 0.28, n - 0.32], color=MUTED, lw=0.6, ls=":")
    b.plot([end, end], [n - 0.32, n + 0.32], color=C["proposed"], lw=2.4)
    b.annotate(
        fmt(lang, end),
        (end, n),
        xytext=(5, 0),
        textcoords="offset points",
        ha="left",
        va="center",
        fontsize=8.4,
    )
    b.set_yticks(range(n + 1))
    b.set_yticklabels([T["w_start"]] + [p[0] for p in parts] + [T["w_end"]], fontsize=8.4)
    b.invert_yaxis()
    b.set_ylim(n + 0.6, -0.6)
    b.set_xlim(1480, 1800)
    b.xaxis.set_major_locator(FixedLocator([1500, 1600, 1700, 1800]))
    thousands_axis(b, lang, "x")
    b.set_xlabel(T["y"])
    b.text(
        1795,
        3,  # the adapter row: free space right of the small bars
        f"{T['w_total']}: {fmt(lang, total, 1)} ms",
        ha="right",
        va="center",
        fontsize=8.4,
        color=MUTED,
    )
    b.set_title(T["pb"], fontsize=9, loc="right")
    fig.tight_layout(w_pad=1.8)
    save(fig, out, "fig4_fatorial_e_parcelas")


def fig_stress(T: dict, lang: str, S: dict, out: Path) -> None:
    """Figure 5: p99 against the fallback rate under four loads (log scale).

    Parameters
    ----------
    T : dict
        Labels of the edition.
    lang : str
        Edition language.
    S : dict
        ``sumario.json``; uses ``E2``, ``E2_rho`` and ``E3``.
    out : pathlib.Path
        Output folder.

    Returns
    -------
    None
        Writes ``fig5_estresse``.
    """
    fig, ax = plt.subplots(figsize=(4.3, 2.6))
    pp = [0.0, 0.041, 0.10, 0.30, 0.50]
    cur = [
        (2.0, [S["E2"]["proposed"][str(p)]["mean"] for p in pp], S["E2_rho"]["proposed"]["0.041"])
    ]
    for lam in (2.4, 2.6, 2.8):
        cur.append(
            (
                lam,
                [S["E3"][f"{lam}|{p}"]["p99"]["mean"] for p in pp],
                S["E3"][f"{lam}|0.041"]["rho"],
            )
        )
    # 95% intervals: E2 (20 replicas) for 2.0, E3 (10 replicas) for the stressed loads
    err = [[S["E2"]["proposed"][str(p)]["ci95"] for p in pp]]
    err += [[S["E3"][f"{lam}|{p}"]["p99"]["ci95"] for p in pp] for lam in (2.4, 2.6, 2.8)]
    cols = ["#009E73", "#E69F00", "#D55E00", "#000000"]
    styles = [("o", "-"), ("s", (0, (4, 1.5))), ("^", (0, (1, 1.2))), ("D", (0, (5, 1.5, 1, 1.5)))]
    for (lam, ys, rho), c, (mk, ls), e in zip(cur, cols, styles, err):
        pct = " %" if lang == "pt-BR" else "%"  # APA: no space before % in English
        lab = f"{fmt(lang, lam, 1)} ({T['rho']} = {fmt(lang, 100 * rho, 1)}{pct})"
        lo = [min(d, 0.9 * y) for d, y in zip(e, ys)]  # log axis: the lower whisker stays positive
        ax.errorbar(
            [100 * x for x in pp],
            ys,
            yerr=[lo, e],
            marker=mk,
            ms=3.6,
            color=c,
            ls=ls,
            lw=1.3,
            capsize=2,
            elinewidth=0.8,
            label=lab,
        )
    ax.set_yscale("log")
    ticks = [1000, 2000, 5000, 10000, 20000, 50000, 100000, 200000]
    ax.yaxis.set_major_locator(FixedLocator(ticks))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt(lang, v)))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_ylim(1200, 200000)
    ax.set_xlim(-2, 52)
    ax.set_xlabel(T["p"])
    ax.set_ylabel(T["y"])
    ax.legend(fontsize=8.4, loc="upper right", title=T["lam"], title_fontsize=8.4)
    save(fig, out, "fig5_estresse")


def main() -> None:
    """Parse the command line and draw the five figures of one edition.

    Returns
    -------
    None
        Writes ten files (SVG and PDF) to the output folder.
    """
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--lang", choices=sorted(TEXT), required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    res = Path(os.environ.get("CIM_RESULTS_DIR", ROOT / "analysis" / "resultados"))
    S = json.loads((res / "sumario.json").read_text(encoding="utf-8"))
    e1b = res / "E1b.json"
    if not e1b.exists():
        raise SystemExit(
            f"{e1b} missing: run `python run_all.py --full` or "
            "`python analysis/experimentos.py E1b` first"
        )
    E1b = json.loads(e1b.read_text(encoding="utf-8"))
    args.out.mkdir(parents=True, exist_ok=True)
    setup_style()
    T = TEXT[args.lang]
    fig_flow(T, args.out)
    fig_tails(T, args.lang, E1b, args.out)
    fig_p99_vs_pi(T, args.lang, S, args.out)
    fig_factorial(T, args.lang, S, args.out)
    fig_stress(T, args.lang, S, args.out)
    print(f"5 figures ({args.lang}) -> {args.out}")


if __name__ == "__main__":
    main()
