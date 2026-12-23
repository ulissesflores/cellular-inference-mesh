# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Draw the README artwork as code: banner, finding cards and results figure in five languages.

The script draws, with matplotlib, the SVG banners, the four finding cards and the results
figure for each README language (en, pt-BR, es, it, he; Hebrew mirrored right to left) in a
light and a dark theme, on a transparent canvas, with the Okabe-Ito palette. It also derives the
dark laboratory lockup PNG from the light one. Every number printed on the cards is read from a
sealed data file of the repository by ``numbers()`` (no drawing) and locked by
``tests/test_readme_art.py``.

Inputs
------
- analysis/resultados/sumario.json (E1, E2, E4, E5 and the factorial block, derived by
  ``analysis/analisar.py``)
- assets/brand/lab-lockup-light.png (original laboratory mark, copied byte for byte from the
  laboratory template folder)

Outputs
-------
- assets/brand/banner-<language>-<light|dark>.svg
- assets/brand/findings-<language>-<light|dark>.svg
- assets/brand/results-<language>-<light|dark>.svg
- assets/brand/lab-lockup-dark.png
- prints the number of figures written

Usage
-----
uv run --no-project --with 'matplotlib>=3.11' --with numpy python -I assets/brand/make_brand.py

Run from the repository root. The artwork uses matplotlib 3.11 or later, newer than the 3.10.9 of
the sealed environment; the SVG files are therefore committed, not rebuilt by ``run_all.py``.

Status
------
Presentation only (post hoc drawing of registered simulation results); no statistic is computed
here beyond differences and rounding of means already stored in ``sumario.json``. Every claim
holds for the simulator only.

Claim map ("no picture without a claim")
----------------------------------------
- ``banner-<language>-<theme>.svg``: the thesis of the report (Codex Hash Research Report
  2026-09): the edge was not saturated; the p99 is the quantile of a mixture of two branches (edge and
  cloud). The icon is the project's own: the two branches join into one output. It is not the
  laboratory mark.
- ``findings-<language>-<theme>.svg``: the four headline findings, in the simulator only.
  (a) edge utilization 59% (baseline) and 74% (proposed) against the ~96% that earlier versions
  assumed (that 96 is a quoted claim of those versions, not a measurement)
  <- ``E1_baseline.rho_core``, ``E1_proposed.rho_core``;
  (b) the queue adds 25 ms to a p99 of 1,577 ms (1.6%)
  <- ``E1_proposed.p99_ms`` minus ``E4_proposed.p99_ms``;
  (c) the baseline p99 falls 127 ms when the fallback rate goes from 30% to 4.1%
  <- ``E2.baseline["0.3"]`` minus ``E2.baseline["0.041"]``;
  (d) the net -162.9 ms at the canonical fallback rates (20 replicates) splits into -230.5 (faster speculative
  cloud branch), +22.2 (attestation), +1.8 (language adapter) and +43.7 (fallback within the
  proposal) <- ``E5["0.3"]`` and ``fatorial``; the rounded parts add to -162.8 and the card
  says so.
- ``results-<language>-<theme>.svg``: Figure 3 of the report: p99 against the fallback rate per
  arm (means of ``E2`` over 20 replicates, 95% half-widths), the dashed line is the chord of
  Equation 4 (key ``convexa``); the baseline curve is concave above its chord.
- ``lab-lockup-{light,dark}.png``: the Codex Hash Research Laboratory mark. The light file is
  the original, unchanged; the dark one is derived here (stroke colour inverted, transparency
  kept). A mark, not a figure: it stays outside the content licence (see NOTICE).

Every language has its own pieces; numbers follow the language (comma decimal and dot thousands
in pt-BR, es and it; dot decimal and comma thousands in en and he; the percent sign has a space
in pt-BR, es and it). Hebrew is drawn mirrored; the correct bidirectional order of the text
needs matplotlib 3.11 or newer (libraqm), checked in ``principal`` and never at import. Text is
converted to outlines (``svg.fonttype = path``) and ``svg.hashsalt`` is fixed, so the SVG does
not depend on installed fonts nor change between runs. No text is drawn below 16 units (11 px at
the display width of 900 px).

Author
------
Carlos Ulisses Flores (Codex Hash Research Laboratory),
ORCID https://orcid.org/0000-0002-6034-7765.
Repository: https://github.com/ulissesflores/cellular-inference-mesh
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.ft2font  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402
from PIL import Image  # noqa: E402  (dependency of matplotlib)

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
MIN_FONT = 16  # 11 px at 900 px of display width (1280 units wide)
ASSUMED_RHO = 96  # percent: the claim of the earlier versions (README 0.3), quoted, not measured

# Okabe-Ito hues; the dark theme swaps blue and vermillion for their lighter siblings of the same
# palette so that arms keep their identity and contrast on the dark card.
THEMES = {
    "light": {
        "ink": "#1F2328",
        "muted": "#57606A",
        "line": "#D0D7DE",
        "card": "#FFFFFF",
        "accent": "#0072B2",
        "base": "#0072B2",
        "prop": "#D55E00",
        "edge": "#009E73",
        "cloud": "#CC79A7",
        "down": "#0072B2",
        "up": "#D55E00",
    },
    "dark": {
        "ink": "#E6EDF3",
        "muted": "#9BA7B4",
        "line": "#30363D",
        "card": "#161B22",
        "accent": "#56B4E9",
        "base": "#56B4E9",
        "prop": "#E69F00",
        "edge": "#009E73",
        "cloud": "#CC79A7",
        "down": "#56B4E9",
        "up": "#E69F00",
    },
}
plt.rcParams.update(
    {"font.family": "DejaVu Sans", "svg.fonttype": "path", "svg.hashsalt": "cim-readme-art"}
)

_LRM = "\u200e"  # keeps numbers, signs and units in left-to-right order inside Hebrew text
_NB = "\u00a0"

# Texts per language. {fields} receive numbers already formatted with the language's rules.
TEXTOS = {
    "en": {
        "dec": ".",
        "rtl": False,
        "banner": (
            "Cellular Inference Mesh",
            "The edge was not saturated: the p99 is the quantile of a mixture of two branches",
            "What the fallback rate moves in the p99 of a simulated edge–cloud inference mesh",
            "Codex Hash Research Report 2026-09",
        ),
        "a_rot": "EDGE UTILIZATION · IN THE SIMULATOR",
        "a_tit": "The edge was not saturated",
        "a_sub": "Utilization of the edge cores, canonical load",
        "a_rows": ("Baseline", "Proposed", "Assumed by earlier versions"),
        "b_rot": "QUEUEING · IN THE SIMULATOR",
        "b_tit": "The queue adds only {ms}",
        "b_sub": "to a p99 of {p99} ({pct} of it)",
        "c_rot": "FALLBACK RATE · IN THE SIMULATOR",
        "c_tit": "The baseline p99 falls {d}",
        "c_sub": "when fallback goes from {a} to {b}",
        "d_rot": "DECOMPOSITION · IN THE SIMULATOR",
        "d_tit": "Four parts of the net drop",
        "d_rows": (
            "Speculative cloud",
            "Attestation",
            "Language adapter",
            "Fallback in proposal",
            "Net drop",
        ),
        "d_foot": "Parts rounded to one decimal add to {sum}",
        "r_rot": "IN THE SIMULATOR · {n} REPLICATES PER POINT · 95% INTERVALS",
        "r_tit": "p99 against the fallback rate, by arm",
        "r_x": "Cloud fallback rate (%)",
        "r_y": "p99 latency (ms)",
        "r_leg": ("baseline", "proposed", "chord (Equation 4)", "canonical point"),
        "r_base": "Baseline, {a} to {b}",
        "r_prop": "Proposed, {a} to {b}",
    },
    "pt-BR": {
        "dec": ",",
        "rtl": False,
        "banner": (
            "Cellular Inference Mesh",
            "A borda não estava saturada: o p99 é o quantil de uma mistura de dois ramos",
            "O que a taxa de contingência move no p99 de uma malha de inferência borda–nuvem "
            "simulada",
            "Codex Hash Research Report 2026-09",
        ),
        "a_rot": "UTILIZAÇÃO DA BORDA · NO SIMULADOR",
        "a_tit": "A borda não estava saturada",
        "a_sub": "Utilização dos núcleos da borda, carga canônica",
        "a_rows": ("Linha de base", "Proposta", "Suposto nas versões antigas"),
        "b_rot": "FILA · NO SIMULADOR",
        "b_tit": "A fila soma só {ms}",
        "b_sub": "a um p99 de {p99} ({pct} dele)",
        "c_rot": "TAXA DE CONTINGÊNCIA · NO SIMULADOR",
        "c_tit": "O p99 da linha de base cai {d}",
        "c_sub": "quando a contingência vai de {a} a {b}",
        "d_rot": "DECOMPOSIÇÃO · NO SIMULADOR",
        "d_tit": "As quatro parcelas da queda líquida",
        "d_rows": (
            "Nuvem especulativa",
            "Atestação",
            "Adaptador de idioma",
            "Contingência (proposta)",
            "Queda líquida",
        ),
        "d_foot": "Parcelas arredondadas a uma casa somam {sum}",
        "r_rot": "NO SIMULADOR · {n} RÉPLICAS POR PONTO · INTERVALOS DE 95%",
        "r_tit": "p99 contra a taxa de contingência, por braço",
        "r_x": "Taxa de contingência à nuvem (%)",
        "r_y": "p99 da latência (ms)",
        "r_leg": ("linha de base", "proposta", "corda (Equação 4)", "ponto canônico"),
        "r_base": "Linha de base, de {a} a {b}",
        "r_prop": "Proposta, de {a} a {b}",
    },
    "es": {
        "dec": ",",
        "rtl": False,
        "banner": (
            "Cellular Inference Mesh",
            "El borde no estaba saturado: el p99 es el cuantil de una mezcla de dos ramas",
            "Qué mueve la tasa de contingencia en el p99 de una malla de inferencia "
            "borde–nube simulada",
            "Codex Hash Research Report 2026-09",
        ),
        "a_rot": "UTILIZACIÓN DEL BORDE · EN EL SIMULADOR",
        "a_tit": "El borde no estaba saturado",
        "a_sub": "Utilización de los núcleos del borde, carga canónica",
        "a_rows": ("Línea base", "Propuesta", "Supuesto en versiones anteriores"),
        "b_rot": "COLA · EN EL SIMULADOR",
        "b_tit": "La cola suma solo {ms}",
        "b_sub": "a un p99 de {p99} ({pct} de él)",
        "c_rot": "TASA DE CONTINGENCIA · EN EL SIMULADOR",
        "c_tit": "El p99 de la línea base baja {d}",
        "c_sub": "cuando la contingencia pasa de {a} a {b}",
        "d_rot": "DESCOMPOSICIÓN · EN EL SIMULADOR",
        "d_tit": "Las cuatro partes de la caída neta",
        "d_rows": (
            "Nube especulativa",
            "Atestación",
            "Adaptador de idioma",
            "Contingencia (propuesta)",
            "Caída neta",
        ),
        "d_foot": "Las partes redondeadas a un decimal suman {sum}",
        "r_rot": "EN EL SIMULADOR · {n} RÉPLICAS POR PUNTO · INTERVALOS DEL 95%",
        "r_tit": "p99 frente a la tasa de contingencia, por brazo",
        "r_x": "Tasa de contingencia a la nube (%)",
        "r_y": "p99 de la latencia (ms)",
        "r_leg": ("línea base", "propuesta", "cuerda (Ecuación 4)", "punto canónico"),
        "r_base": "Línea base, de {a} a {b}",
        "r_prop": "Propuesta, de {a} a {b}",
    },
    "it": {
        "dec": ",",
        "rtl": False,
        "banner": (
            "Cellular Inference Mesh",
            "L'edge non era saturo: il p99 è il quantile di una miscela di due rami",
            "Che cosa muove il tasso di ripiego nel p99 di una rete di inferenza edge–cloud "
            "simulata",
            "Codex Hash Research Report 2026-09",
        ),
        "a_rot": "UTILIZZO DELL'EDGE · NEL SIMULATORE",
        "a_tit": "L'edge non era saturo",
        "a_sub": "Utilizzo dei core edge, carico canonico",
        "a_rows": ("Riferimento", "Proposta", "Ipotizzato nelle versioni precedenti"),
        "b_rot": "CODA · NEL SIMULATORE",
        "b_tit": "La coda aggiunge solo {ms}",
        "b_sub": "a un p99 di {p99} ({pct} del totale)",
        "c_rot": "TASSO DI RIPIEGO · NEL SIMULATORE",
        "c_tit": "Il p99 di riferimento scende di {d}",
        "c_sub": "quando il ripiego passa da {a} a {b}",
        "d_rot": "SCOMPOSIZIONE · NEL SIMULATORE",
        "d_tit": "Le quattro parti del calo netto",
        "d_rows": (
            "Cloud speculativo",
            "Attestazione",
            "Adattatore linguistico",
            "Ripiego (proposta)",
            "Calo netto",
        ),
        "d_foot": "Le parti arrotondate a un decimale sommano {sum}",
        "r_rot": "NEL SIMULATORE · {n} REPLICHE PER PUNTO · INTERVALLI AL 95%",
        "r_tit": "p99 in funzione del tasso di ripiego, per braccio",
        "r_x": "Tasso di ripiego sul cloud (%)",
        "r_y": "p99 della latenza (ms)",
        "r_leg": ("riferimento", "proposta", "corda (Equazione 4)", "punto canonico"),
        "r_base": "Riferimento, da {a} a {b}",
        "r_prop": "Proposta, da {a} a {b}",
    },
    "he": {
        "dec": ".",
        "rtl": True,
        "banner": (
            "Cellular Inference Mesh",
            "הקצה לא היה רווי: ה־p99 הוא הקוונטיל של תערובת של שני ענפים",
            "מה שיעור ההסטה לענן מזיז ב־p99 של רשת הסקה מדומה בין הקצה לענן",
            "Codex Hash Research Report 2026-09",
        ),
        "a_rot": "ניצולת הקצה · בסימולטור",
        "a_tit": "הקצה לא היה רווי",
        "a_sub": "ניצולת ליבות הקצה, עומס קנוני",
        "a_rows": ("קו בסיס", "ההצעה", "ההנחה בגרסאות קודמות"),
        "b_rot": "תור · בסימולטור",
        "b_tit": "התור מוסיף רק {ms}",
        "b_sub": "ל־p99 של {p99} ({pct} ממנו)",
        "c_rot": "שיעור ההסטה לענן · בסימולטור",
        "c_tit": "ה־p99 של קו הבסיס יורד ב־{d}",
        "c_sub": "כששיעור ההסטה יורד מ־{a} ל־{b}",
        "d_rot": "פירוק · בסימולטור",
        "d_tit": "ארבעת מרכיבי הירידה נטו",
        "d_rows": ("ענן ספקולטיבי", "אימות (attestation)", "מתאם שפה", "הסטה בהצעה", "ירידה נטו"),
        "d_foot": "המרכיבים המעוגלים לספרה אחת מסתכמים ב־{sum}",
        "r_rot": "בסימולטור · {n} הרצות לכל נקודה · רווחי 95%",
        "r_tit": "\u200fp99 לפי שיעור ההסטה לענן, לפי תצורה",  # RLM: the line starts with Latin text
        "r_x": "שיעור ההסטה לענן (%)",
        "r_y": "זמן תגובה p99 (ms)",
        "r_leg": ("קו בסיס", "ההצעה", "מיתר (משוואה 4)", "נקודה קנונית"),
        "r_base": "קו בסיס, מ־{a} ל־{b}",
        "r_prop": "ההצעה, מ־{a} ל־{b}",
    },
}


def numbers():
    """Read from the sealed data the numbers the cards print, already rounded as printed.

    Returns
    -------
    dict
        ``rho`` (edge utilization in %, baseline and proposed, and the assumed 96 of the earlier
        versions), ``queue`` (ms added by the queue, p99 of the proposal in ms, share in %),
        ``fall`` (baseline p99 at 30% and at 4.1% fallback, the fall between them, and the rise
        of the proposal between the same rates), ``parts`` (the four parts of the net difference,
        the net, and the sum of the parts rounded to one decimal) and ``n_replicates`` (E2).
    """
    s = json.loads((ROOT / "analysis/resultados/sumario.json").read_text(encoding="utf-8"))
    b1, p1, e4p = s["E1_baseline"], s["E1_proposed"], s["E4_proposed"]
    e2b, e2p, e5, fat = s["E2"]["baseline"], s["E2"]["proposed"], s["E5"]["0.3"], s["fatorial"]
    parts = {
        "cloud": e5["nuvem_especulativa"]["mean"],
        "attest": e5["atestacao"]["mean"],
        "adapter": e5["lora"]["mean"],
        "route": fat["rota_no_proposed"]["mean"],
    }
    queue_ms = p1["p99_ms"]["mean"] - e4p["p99_ms"]["mean"]
    return {
        "rho": {
            "baseline": round(b1["rho_core"]["mean"] * 100),
            "proposed": round(p1["rho_core"]["mean"] * 100),
            "assumed": ASSUMED_RHO,
        },
        "queue": {
            "ms": round(queue_ms),
            "p99_ms": round(p1["p99_ms"]["mean"]),
            "share_pct": round(queue_ms / p1["p99_ms"]["mean"] * 100, 1),
        },
        "fall": {
            "pi_from": 30,
            "pi_to": 4.1,
            "p99_from": round(e2b["0.3"]["mean"]),
            "p99_to": round(e2b["0.041"]["mean"]),
            "delta_ms": round(e2b["0.3"]["mean"] - e2b["0.041"]["mean"]),
            "proposed_rise_ms": round(e2p["0.041"]["mean"] - e2p["0.3"]["mean"]),
        },
        "parts": {
            **{k: round(v, 1) for k, v in parts.items()},
            "net": round(fat["total"]["mean"], 1),
            "rounded_sum": round(sum(round(v, 1) for v in parts.values()), 1),
        },
        "n_replicates": e2b["0.3"]["n"],
    }


def curves():
    """Series of the results figure: ``E2`` means, 95% half-widths and the chord, per arm.

    Returns
    -------
    dict
        For each arm, ``pi`` (percent), ``mean``, ``ci`` and ``chord`` lists in ascending order.
    """
    s = json.loads((ROOT / "analysis/resultados/sumario.json").read_text(encoding="utf-8"))
    out = {}
    for arm in ("baseline", "proposed"):
        e2 = s["E2"][arm]
        ps = sorted(float(k) for k in e2 if k != "convexa")
        out[arm] = {
            "pi": [round(100 * p, 1) for p in ps],
            "mean": [e2[str(p)]["mean"] for p in ps],
            "ci": [e2[str(p)]["ci95"] for p in ps],
            "chord": [e2["convexa"][str(p)] for p in ps],
        }
    return out


def numero(v, casas, lg, sinal=False):
    """Format a number with the decimal and thousands marks of the language.

    Parameters
    ----------
    v : float or int
        Value.
    casas : int
        Decimal places.
    lg : dict
        Entry of ``TEXTOS``.
    sinal : bool
        Print ``+`` before positive values (the minus is always U+2212).

    Returns
    -------
    str
        ``1,577`` and ``-162.9`` in English and Hebrew; ``1.577`` and ``-162,9`` in the others.
    """
    s = f"{abs(v):,.{casas}f}"
    if lg["dec"] == ",":
        s = s.translate(str.maketrans(",.", ".,"))
    return ("\u2212" if v < 0 else "+" if sinal else "") + s


def ltr(s, lg):
    """Wrap ``s`` in left-to-right marks inside Hebrew text so sign and unit keep their place."""
    return f"{_LRM}{s}{_LRM}" if lg["rtl"] else s


def pct(v, casas, lg, sinal=False):
    """Number plus percent sign, spaced as the language writes it."""
    espaco = _NB if lg["dec"] == "," else ""  # pt-BR, es and it space the sign; en and he do not
    return ltr(numero(v, casas, lg, sinal) + espaco + "%", lg)


def ms(v, casas, lg, sinal=False):
    """Number plus millisecond unit, with a no-break space."""
    return ltr(numero(v, casas, lg, sinal) + _NB + "ms", lg)


def caixa(ax, x, y, w, h, fc, ec="none", lw=0.0, r=6, **kw):
    """Draw a rounded rectangle.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Target axes.
    x, y, w, h : float
        Lower-left corner, width and height.
    fc, ec : str
        Fill and edge colours.
    lw : float
        Edge width.
    r : float
        Corner radius.
    **kw
        Passed to ``FancyBboxPatch`` (e.g. ``linestyle``).
    """
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, **kw
        )
    )


class Tela:
    """Transparent figure whose axes cover the whole canvas, in points, drawn left or right first.

    All layout goes through ``texto``, ``caixa`` and ``linha``: with ``rtl`` true, x is mirrored
    (``x -> width - x``) and the horizontal alignment flips, so the same layout code serves
    Hebrew.

    Parameters
    ----------
    largura, altura : int
        Size in points (one unit = one point, the scale of the fonts).
    rtl : bool
        Draw mirrored, right to left.
    """

    def __init__(self, largura, altura, rtl=False):
        """Create the transparent figure and one axes spanning it in point units."""
        self.fig = plt.figure(figsize=(largura / 72, altura / 72), facecolor="none")
        self.ax = self.fig.add_axes((0, 0, 1, 1))
        self.ax.set_xlim(0, largura)
        self.ax.set_ylim(0, altura)
        self.ax.axis("off")
        self.largura, self.rtl = largura, rtl

    def mx(self, x, w=0):
        """Mirror the left edge ``x`` of a block of width ``w`` when drawing right to left."""
        return self.largura - x - w if self.rtl else x

    def caixa(self, x, y, w, h, *a, **kw):
        """Rounded rectangle (see ``caixa``), mirrored in ``rtl``."""
        caixa(self.ax, self.mx(x, w), y, w, h, *a, **kw)

    def linha(self, x0, x1, y0, y1, **kw):
        """Line segment, mirrored in ``rtl``."""
        self.ax.plot([self.mx(x0), self.mx(x1)], [y0, y1], **kw)

    def ponto(self, x, y, **kw):
        """Marker at (x, y), mirrored in ``rtl``."""
        self.ax.plot([self.mx(x)], [y], **kw)

    def texto(self, x, y, s, maxw=None, ha="left", **kw):
        """Write ``s`` at (x, y); shrink the font to fit ``maxw`` points but never below 16.

        Parameters
        ----------
        x, y : float
            Anchor, in left-to-right orientation.
        s : str
            Text.
        maxw : float, optional
            Maximum width in points; translations differ in length and must not spill.
        ha : str
            ``left``, ``right`` or ``center``, flipped in ``rtl``.
        **kw
            Passed to ``Axes.text``.

        Raises
        ------
        ValueError
            If fitting the text would need a font below ``MIN_FONT``.
        """
        if self.rtl:
            x, ha = self.largura - x, {"left": "right", "right": "left"}.get(ha, ha)
        return self.cru(x, y, s, maxw, ha=ha, **kw)

    def cru(self, x, y, s, maxw=None, **kw):
        """Write text at raw (unmirrored) coordinates, with the same fit rule as ``texto``."""
        if kw["fontsize"] < MIN_FONT:
            raise ValueError(f"fonte {kw['fontsize']} < {MIN_FONT}: {s}")
        t = self.ax.text(x, y, s, **kw)
        if maxw:
            w = t.get_window_extent(self.fig.canvas.get_renderer()).width * 72 / self.fig.dpi
            if w > maxw:
                novo = t.get_fontsize() * maxw / w * 0.98
                if novo < MIN_FONT:
                    raise ValueError(f"{s!r} pede fonte {novo:.1f} < {MIN_FONT}")
                t.set_fontsize(novo)
                print(f"  fonte x{maxw / w * 0.98:.2f}: {s}")
        return t

    def salvar(self, nome):
        """Write the SVG to ``OUT`` without a date in the metadata and close the figure."""
        self.fig.savefig(OUT / nome, transparent=True, metadata={"Date": None})
        plt.close(self.fig)


def icone(tl, x, y, s, t):
    """Draw the project icon: edge and cloud branches joining into one output (not mirrored).

    Parameters
    ----------
    tl : Tela
        Target screen; the block is placed mirrored in ``rtl`` but drawn in its own orientation.
    x, y : float
        Lower-left corner in left-to-right orientation.
    s : float
        Side of the square.
    t : dict
        Theme colours.
    """
    ax, x0 = tl.ax, tl.mx(x, s)

    def p(u, v):
        """Map icon-relative coordinates (0 to 1) to canvas points."""
        return (x0 + u * s, y + v * s)

    caixa(ax, x0, y, s, s, t["card"], t["line"], 1.5, r=s * 0.18)
    lw = s * 0.035
    for ini, c1, cor in (
        ((0.36, 0.70), (0.52, 0.70), t["edge"]),
        ((0.38, 0.30), (0.52, 0.30), t["cloud"]),
    ):
        verts = [p(*ini), p(*c1), p(0.50, 0.50), p(0.62, 0.50)]
        ax.add_patch(
            PathPatch(
                MPath(verts, [MPath.MOVETO, MPath.CURVE4, MPath.CURVE4, MPath.CURVE4]),
                fc="none",
                ec=cor,
                lw=lw,
                capstyle="round",
            )
        )
    ax.plot(
        *zip(p(0.62, 0.50), p(0.74, 0.50), strict=True),
        color=t["ink"],
        lw=lw,
        solid_capstyle="round",
    )
    ax.add_patch(Circle(p(0.82, 0.50), s * 0.075, fc=t["ink"], ec="none"))
    ax.add_patch(Circle(p(0.82, 0.50), s * 0.125, fc="none", ec=t["muted"], lw=1.4, ls=(0, (3, 2))))
    caixa(ax, *p(0.14, 0.60), s * 0.20, s * 0.20, t["edge"], r=s * 0.04)  # edge: a small box
    caixa(ax, *p(0.11, 0.22), s * 0.26, s * 0.10, t["cloud"], r=s * 0.05)  # cloud: base and puffs
    ax.add_patch(Circle(p(0.19, 0.33), s * 0.06, fc=t["cloud"], ec="none"))
    ax.add_patch(Circle(p(0.28, 0.35), s * 0.075, fc=t["cloud"], ec="none"))


def banner(lg, tema, t):
    """Draw the README banner for one language and theme.

    Parameters
    ----------
    lg : str
        Language code (key of ``TEXTOS``).
    tema : str
        Theme name (goes in the file name).
    t : dict
        Theme colours.
    """
    L = TEXTOS[lg]
    tl = Tela(1280, 300, L["rtl"])
    icone(tl, 64, 86, 128, t)
    nome, tese, relatorio, tag = L["banner"]
    tl.texto(232, 190, nome, 1000, color=t["ink"], fontsize=46, fontweight="bold")
    tl.texto(232, 140, tese, 1000, color=t["accent"], fontsize=25, fontweight="bold")
    tl.texto(232, 98, relatorio, 1000, color=t["ink"], fontsize=19)
    tl.texto(232, 62, tag, 1000, color=t["muted"], fontsize=16)
    tl.salvar(f"banner-{lg}-{tema}.svg")


def cartao(tl, x, y, t, rot, tit, sub=None):
    """Draw the frame of a finding card (600 x 300) with source label, title and subtitle."""
    tl.caixa(x, y, 600, 300, t["card"], t["line"], 1.4, r=14)
    tl.texto(x + 28, y + 262, rot, 544, color=t["accent"], fontsize=16, fontweight="bold")
    tl.texto(x + 28, y + 224, tit, 544, color=t["ink"], fontsize=24, fontweight="bold")
    if sub:
        tl.texto(x + 28, y + 194, sub, 544, color=t["muted"], fontsize=17)


def cartao_utilizacao(tl, x, y, t, L, n):
    """Card (a): utilization of the edge, baseline and proposed against the assumed ~96%."""
    cartao(tl, x, y, t, L["a_rot"], L["a_tit"], L["a_sub"])
    r = n["rho"]
    vals = (r["baseline"], r["proposed"], r["assumed"])
    for i, (rot, v, cor) in enumerate(zip(L["a_rows"], vals, (t["base"], t["prop"], None))):
        yy = y + 124 - i * 46
        tl.texto(x + 28, yy + 26, rot, 544, color=t["ink"], fontsize=16)
        tl.caixa(x + 28, yy, 400, 20, t["line"], r=4)
        w = 4 * v
        if cor:
            tl.caixa(x + 28, yy, w, 20, cor, r=4)
            txt = pct(v, 0, L)
        else:
            tl.caixa(x + 28, yy, w, 20, "none", t["muted"], 1.6, r=4, linestyle=(0, (4, 3)))
            txt = ltr("~", L) + pct(v, 0, L)
        tl.texto(x + 28 + w + 10, yy + 1, txt, color=t["ink"], fontsize=19, fontweight="bold")


def cartao_fila(tl, x, y, t, L, n):
    """Card (b): the queue adds 25 ms to a p99 of 1,577 ms."""
    q = n["queue"]
    cartao(
        tl,
        x,
        y,
        t,
        L["b_rot"],
        L["b_tit"].format(ms=ms(q["ms"], 0, L)),
        L["b_sub"].format(p99=ms(q["p99_ms"], 0, L), pct=pct(q["share_pct"], 1, L)),
    )
    tl.texto(x + 28, y + 112, ms(q["ms"], 0, L), 300, color=t["up"], fontsize=52, fontweight="bold")
    por_ms = 544 / q["p99_ms"]
    tl.caixa(x + 28, y + 56, 544, 26, t["line"], r=5)
    tl.caixa(x + 28 + 544 - q["ms"] * por_ms, y + 56, q["ms"] * por_ms, 26, t["up"], r=2)
    tl.texto(x + 28, y + 26, "0", color=t["muted"], fontsize=16)
    tl.texto(x + 572, y + 26, ms(q["p99_ms"], 0, L), color=t["muted"], fontsize=16, ha="right")


def cartao_queda(tl, x, y, t, L, n):
    """Card (c): the baseline p99 falls 127 ms from 30% to 4.1% fallback (a two-point dumbbell)."""
    f = n["fall"]
    a, b = pct(f["pi_from"], 0, L), pct(f["pi_to"], 1, L)
    cartao(
        tl,
        x,
        y,
        t,
        L["c_rot"],
        L["c_tit"].format(d=ms(f["delta_ms"], 0, L)),
        L["c_sub"].format(a=a, b=b),
    )
    lo, hi, x0, larg = 1550, 1800, x + 56, 488

    def px(v):
        """Map a p99 value in ms to the x coordinate of the card scale."""
        return x0 + (v - lo) / (hi - lo) * larg

    yy = y + 104
    tl.linha(x0, x0 + larg, yy, yy, color=t["line"], lw=3, solid_capstyle="round")
    xa, xb = px(f["p99_from"]), px(f["p99_to"])
    tl.linha(xa, xb, yy + 26, yy + 26, color=t["down"], lw=3)
    tl.ponto(xb - 1, yy + 26, color=t["down"], marker=">" if tl.rtl else "<", ms=10)
    tl.texto(
        (xa + xb) / 2,
        yy + 40,
        ms(-f["delta_ms"], 0, L),
        200,
        color=t["down"],
        fontsize=30,
        fontweight="bold",
        ha="center",
    )
    for xx, pi_txt, v, cor in ((xb, b, f["p99_to"], t["base"]), (xa, a, f["p99_from"], t["muted"])):
        tl.ponto(xx, yy, color=cor, marker="o", ms=13)
        tl.texto(xx, yy - 34, pi_txt, color=t["ink"], fontsize=19, fontweight="bold", ha="center")
        tl.texto(xx, yy - 58, ms(v, 0, L), color=t["muted"], fontsize=16, ha="center")


def cartao_parcelas(tl, x, y, t, L, n):
    """Card (d): the four parts of the net difference as bars around zero, and the net."""
    pr = n["parts"]
    cartao(tl, x, y, t, L["d_rot"], L["d_tit"])
    linhas = (pr["cloud"], pr["attest"], pr["adapter"], pr["route"], pr["net"])
    zero, esc = x + 399, 0.7
    tl.linha(zero, zero, y + 46, y + 200, color=t["muted"], lw=1.2)
    for i, (rot, v) in enumerate(zip(L["d_rows"], linhas)):
        yy = y + 166 - i * 28 - (14 if i == 4 else 0)
        cor = t["ink"] if i == 4 else (t["down"] if v < 0 else t["up"])
        tl.texto(
            x + 234,
            yy + 2,
            rot,
            206,
            color=t["ink"],
            fontsize=16,
            ha="right",
            fontweight="bold" if i == 4 else "normal",
        )
        w = max(abs(v) * esc, 2)
        tl.caixa(zero if v >= 0 else zero - w, yy, w, 18, cor, r=3)
        xv = zero + w + 8 if v >= 0 else zero + 8
        tl.texto(
            xv, yy + 1, ms(v, 1, L, sinal=True), color=t["ink"], fontsize=17, fontweight="bold"
        )
    tl.linha(x + 28, x + 572, y + 78, y + 78, color=t["line"], lw=1.2)
    tl.texto(
        x + 28,
        y + 16,
        L["d_foot"].format(sum=ms(pr["rounded_sum"], 1, L)),
        544,
        color=t["muted"],
        fontsize=16,
    )


def achados(lg, tema, t, n):
    """Draw the four finding cards (2 x 2) for one language and theme.

    Parameters
    ----------
    lg : str
        Language code (key of ``TEXTOS``).
    tema : str
        Theme name (goes in the file name).
    t : dict
        Theme colours.
    n : dict
        Output of ``numbers()``.
    """
    L = TEXTOS[lg]
    tl = Tela(1280, 640, L["rtl"])
    cartao_utilizacao(tl, 30, 330, t, L, n)
    cartao_fila(tl, 650, 330, t, L, n)
    cartao_queda(tl, 30, 10, t, L, n)
    cartao_parcelas(tl, 650, 10, t, L, n)
    tl.salvar(f"findings-{lg}-{tema}.svg")


def marca_escura():
    """Derive ``lab-lockup-dark.png`` from the light original: black stroke becomes dark ``ink``."""
    clara = Image.open(OUT / "lab-lockup-light.png").convert("RGBA")
    r, g, b = (int(THEMES["dark"]["ink"][i : i + 2], 16) for i in (1, 3, 5))
    escura = Image.new("RGBA", clara.size, (r, g, b, 0))
    escura.putalpha(clara.getchannel("A"))
    escura.save(OUT / "lab-lockup-dark.png", optimize=True)


def legenda(tl, x, y, t, L):
    """Draw the four-entry legend of the results figure (line samples are not mirrored)."""
    rotulos = L["r_leg"]
    for k, rot in enumerate(rotulos):
        yy = y - k * 30
        if k == 0:
            tl.linha(x, x + 40, yy + 5, yy + 5, color=t["base"], lw=2.2)
            tl.ponto(x + 20, yy + 5, color=t["base"], marker="o", ms=7)
        elif k == 1:
            tl.linha(x, x + 40, yy + 5, yy + 5, color=t["prop"], lw=2.2)
            tl.ponto(x + 20, yy + 5, color=t["prop"], marker="s", ms=7)
        elif k == 2:
            tl.linha(x, x + 40, yy + 5, yy + 5, color=t["muted"], lw=1.6, ls="--")
        else:
            tl.ponto(x + 20, yy + 5, mfc="none", mec=t["ink"], marker="o", ms=13, mew=1.4)
        tl.texto(x + 54, yy, rot, 236, color=t["ink"], fontsize=16)


def resultados(lg, tema, t, n, c):
    """Draw the Results figure: p99 against the fallback rate per arm, with the chord.

    Parameters
    ----------
    lg : str
        Language code (key of ``TEXTOS``).
    tema : str
        Theme name (goes in the file name).
    t : dict
        Theme colours.
    n : dict
        Output of ``numbers()``.
    c : dict
        Output of ``curves()``.
    """
    L = TEXTOS[lg]
    tl = Tela(1280, 470, L["rtl"])
    tl.caixa(30, 10, 1220, 450, t["card"], t["line"], 1.4, r=14)
    tl.texto(
        58,
        424,
        L["r_rot"].format(n=n["n_replicates"]),
        1164,
        color=t["accent"],
        fontsize=16,
        fontweight="bold",
    )
    tl.texto(58, 386, L["r_tit"], 1164, color=t["ink"], fontsize=24, fontweight="bold")
    # the plot keeps its x axis left to right in every language; only its place and the text mirror
    px0, pw, pb, ph = 150, 680, 84, 266
    left = tl.mx(px0, pw)
    ax = tl.fig.add_axes((left / 1280, pb / 470, pw / 1280, ph / 470))
    ax.set_facecolor("none")
    for arm, cor, mk in (("base", t["base"], "o"), ("prop", t["prop"], "s")):
        d = c["baseline" if arm == "base" else "proposed"]
        ax.errorbar(
            d["pi"],
            d["mean"],
            yerr=d["ci"],
            color=cor,
            marker=mk,
            ms=5,
            lw=2.2,
            capsize=3,
            zorder=3,
        )
        ax.plot(d["pi"], d["chord"], color=cor, ls="--", lw=1.4, alpha=0.9, zorder=2)
    for arm, pi_c in (("baseline", 30.0), ("proposed", 4.1)):  # canonical points
        d = c[arm]
        y_c = d["mean"][d["pi"].index(pi_c)]
        ax.plot([pi_c], [y_c], marker="o", ms=15, mfc="none", mec=t["ink"], mew=1.4, zorder=4)
    ax.set_xlim(-3, 103)
    ax.set_ylim(1350, 1900)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_yticks([1400, 1600, 1800])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: numero(v, 0, L)))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: numero(v, 0, L)))
    ax.tick_params(colors=t["muted"], labelsize=16, length=4)
    ax.grid(axis="y", color=t["line"], lw=0.8)
    for lado, sp in ax.spines.items():
        sp.set_visible(lado in ("left", "bottom"))
        sp.set_color(t["line"])
    tl.cru(left, 360, L["r_y"], pw, ha="left", color=t["muted"], fontsize=16)
    tl.cru(left + pw / 2, 34, L["r_x"], pw, ha="center", color=t["muted"], fontsize=16)
    # side panel: legend and the two canonical-step callouts
    sx = 900
    legenda(tl, sx, 330, t, L)
    tl.linha(sx, sx + 310, 214, 214, color=t["line"], lw=1.2)
    f = n["fall"]
    a, b = pct(f["pi_from"], 0, L), pct(f["pi_to"], 1, L)
    for yy, chave, v, cor in (
        (140, "r_base", -f["delta_ms"], t["down"]),
        (64, "r_prop", f["proposed_rise_ms"], t["up"]),
    ):
        tl.texto(sx, yy + 40, L[chave].format(a=a, b=b), 300, color=t["ink"], fontsize=16)
        tl.texto(sx, yy, ms(v, 0, L, sinal=True), 300, color=cor, fontsize=34, fontweight="bold")
    tl.salvar(f"results-{lg}-{tema}.svg")


def principal():
    """Write banners, cards and results figures in every language and theme, and the dark mark."""
    if not hasattr(matplotlib.ft2font, "__libraqm_version__"):
        raise SystemExit("Hebrew needs matplotlib >= 3.11 (libraqm) for the text order")
    n, c = numbers(), curves()
    for lg in TEXTOS:
        for tema, t in THEMES.items():
            banner(lg, tema, t)
            achados(lg, tema, t, n)
            resultados(lg, tema, t, n, c)
    marca_escura()
    print(f"{3 * len(TEXTOS) * len(THEMES)} figuras -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    principal()
