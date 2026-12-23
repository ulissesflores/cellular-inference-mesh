<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-he-dark.svg">
  <img src="assets/brand/banner-he-light.svg" width="100%" alt="Cellular Inference Mesh. הקצה לא היה רווי: ה־p99 הוא הקוונטיל של תערובת של שני ענפים">
</picture>

<h3>סימולטור אירועים בדידים של הסקה של LLM בין הקצה לענן, ובחינה מחדש של ההשערה שגרסאותיו הקודמות העלו.</h3>

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20108648.svg)](https://doi.org/10.5281/zenodo.20108648)
[![Code: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![Data and text: CC BY 4.0](https://img.shields.io/badge/data%20%26%20text-CC%20BY%204.0-lightgrey.svg)](LICENSES/CC-BY-4.0.txt)
[![Python 3.14](https://img.shields.io/badge/python-3.14_(sealed)-blue.svg)](requirements.lock)
[![tests](https://img.shields.io/badge/tests-75_passing-brightgreen.svg)](tests/)
[![CI](https://github.com/ulissesflores/cellular-inference-mesh/actions/workflows/ci.yml/badge.svg)](https://github.com/ulissesflores/cellular-inference-mesh/actions/workflows/ci.yml)
[![REUSE compliant](https://img.shields.io/badge/REUSE-compliant-green.svg)](REUSE.toml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/ulissesflores/cellular-inference-mesh/badge)](https://scorecard.dev/viewer/?uri=github.com/ulissesflores/cellular-inference-mesh)
[![reproducible](https://img.shields.io/badge/reproducible-SHA--256_seal-blueviolet.svg)](REPRODUCIBILITY.md)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ulissesflores/cellular-inference-mesh/blob/main/colab/replication.ipynb)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18552/badge)](https://www.bestpractices.dev/projects/18552)

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · [Italiano](README.it.md) · **עברית**

</div>

<div dir="rtl">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/findings-he-dark.svg">
  <img src="assets/brand/findings-he-light.svg" width="100%" alt="ארבעה ממצאים, בסימולטור. ניצול הקצה נמדד ב־59% (קו הבסיס) וב־74% (המוצעת), ולא ה־96% שההשערה הניחה. התור מוסיף 25 ms ל־p99 של 1,577 ms. ה־p99 של קו הבסיס יורד ב־127 ms כששיעור ההסטה לענן יורד מ־30% ל־4.1%. ההפרש של 162.9 ms בין התאים הקנוניים הוא ‎−230.5 ms מענף הענן הספקולטיבי המהיר יותר, ‎+22.2 ms של אימות, ‎+1.8 ms של מתאם ו־‎+43.7 ms משיעור הסטה נמוך יותר.">
</picture>

<picture>
  <img src="assets/demo/verify.gif" width="100%" alt="הקלטת מסוף: run_all.py --verify-seal מחשב מחדש את סכומי הביקורת של ההרצה החתומה ומדווח על אפס סטיות; אחר כך pytest מריץ את הבדיקות שקושרות את המספרים המרכזיים ואת מספרי הטבלאות של המאמר">
</picture>
<p align="center"><sub>הפעלה חוזרת של הבדיקה החתומה, ללא רשת. תסריט ב־<a href="https://github.com/charmbracelet/vhs">vhs</a> ב־<a href="assets/demo/">assets/demo/</a>; מוקלט מ־checkout נקי אחרי החותם הסופי.</sub></p>

</div>

> [!IMPORTANT]
> **ממצא.** גרסאות ‎0.3.x‎ קבעו שהשהיית ה־p99 של הרשת אינה רגישה לשיעור ההסטה לענן, מפני שהקצה רווי (ניצול קרוב ל־0.96).
> בסימולטור הזה הוא אינו רווי: ניצול הקצה שנמדד הוא 59% (קו הבסיס) ו־74% (המוצעת); התור מוסיף ‎0.2 ms ו־25 ms ל־p99;
> ה־p99 של קו הבסיס יורד ב־127 ms (7.3%) כששיעור ההסטה לענן יורד מ־30% ל־4.1%. ה־p99 הוא הקוונטיל של תערובת של שני
> ענפים ונמצא בין ערכי ה־p99 שלהם. היחס ‎1.10x‎ בין הזרועות נובע בעיקר מענף הענן המהיר יותר של המוצעת (פענוח ספקולטיבי,
> ‎−230.5 ms), ובחלקו מקוזז על ידי האימות (‎+22.2 ms) ועל ידי הורדת שיעור ההסטה בתוך המוצעת (‎+43.7 ms). בריווי אמיתי
> (2.6 פקודות לשנייה לכל רכב) הורדת שיעור ההסטה מעלה את ה־p99 מ־1,571 ms ל־3,813 ms, כי לענן המדומה אין תור. התוצאות
> תקפות לסימולטור, לא לצי אמיתי.

<div dir="rtl">

## המאמר

*מה שיעור ההסטה לענן מזיז ב־p99 של רשת הסקה מדומה בין הקצה לענן* (Codex Hash Research Report 2026-09), באנגלית
ובפורטוגזית (ברזיל). המאמר מופקד ברשומות Zenodo משלו: המהדורה האנגלית [PDF](docs/paper/paper-final-en.pdf), DOI ‎[10.5281/zenodo.25514767](https://doi.org/10.5281/zenodo.25514767)‎; המהדורה בפורטוגזית (ברזיל) [PDF](docs/paper/paper-final.pdf), DOI ‎[10.5281/zenodo.25514743](https://doi.org/10.5281/zenodo.25514743)‎. קובץ ה־DOCX של כל מהדורה נמצא ליד ה־PDF שלה. המספרים המרכזיים ומספרי הטבלאות הם קביעות ב־
[‎`tests/test_paper_numbers.py`‎](tests/test_paper_numbers.py). קוראי עברית, ספרדית ואיטלקית מסתייעים במהדורה האנגלית.

## מקור ומה השתנה

המאגר הזה נולד במאי 2026 כעבודה אקדמית: הגרסאות 0.1.0 עד 0.3.2 ליוו דוח של קורס לתואר מתקדם, וקובצי ה־PDF
וה־DOCX של הדוח נוספו ל־‎`docs/paper/`‎ אחרי גרסה 0.3.2. שני דברים בגרסאות האלה היו שגויים: השערת הצינור הרווי
הסבירה את השיפור הקטן ב־p99 בקצה שפועל בניצולת של כ־96%, ניצולת שמעולם לא חושבה (הניצולת שנמדדה היא 59% ו־74%),
ויומן השינויים של 0.3.0 אומר שהשכפולים מגרילים פרמטרים, בעוד שהקוד משנה רק את הזרע; גם האינטגרציה הרציפה נכשלה
בהתקנה בכל הרצה. גרסה 0.4.0 מוציאה את הדוח מהעץ הנוכחי, מתקנת את ההתקנה, מוסיפה מדידה לסימולטור בלי לשנות אותו,
בוחנת מחדש את ההשערה במקומה ([ADR 0001](docs/adr/0001-re-examine-the-conjecture-in-place.md)) ומוסיפה את המאמר שלמעלה כמלווה של החבילה. הקבצים הקודמים נשארים בהיסטוריה של
git (commit [‎`7175369`‎](https://github.com/ulissesflores/cellular-inference-mesh/commit/7175369)), וגרסה 0.3.2 נשארת בארכיון עם DOI משלה ([‎10.5281/zenodo.20109260‎](https://doi.org/10.5281/zenodo.20109260)).

## מה העבודה הזו תורמת

1. **בחינה מחדש במקום.** הטענה של סדרת ‎0.3.x‎ נשארת ב־[‎`docs/saturated-pipeline-conjecture.md`‎](docs/saturated-pipeline-conjecture.md)
   עם הערת מצב: נבחנה, ללא תמיכה בסימולטור ([ADR 0001](docs/adr/0001-re-examine-the-conjecture-in-place.md)).
2. **חבילת ניתוח** ([‎`analysis/`‎](analysis/)): מכשור של הסימולטור שמשחזר את
   ‎`output/raw_replicas.jsonl`‎ שכפול אחר שכפול, ניסויים E1 עד E8, הקוונטיל המדויק של תערובת של שני ענפים,
   פקטוריאלי 2x2 עם ייחוס שאפלי, וההשערות שנכתבו לפני E2 ו־E3 (SHA-256 מודפס במאמר).
3. **רישום חתום שאפשר להריץ מחדש.** ‎`python run_all.py --full`‎ מריץ מחדש את מונטה קרלו הקנוני (300 שכפולים x
   3 תרחישים x 2 זרועות x 1,800 שניות מדומות, זרע 42) ואת E1 עד E8, ודורש שהפלטים הקנוניים ו־‎`sumario.json`‎ יהיו זהים בייט־בייט לשמורים, יומן השיפועים יתאים כטקסט (רווחים בתחילה ובסוף מתעלמים) ושערכי E1 עד E8 יהיו שווים;
   ‎`--verify-seal`‎ מחשב מחדש את החותם תוך שניות.

## במבט אחד

| | |
|---|---|
| סימולטור | מודל אירועים בדידים ב־Salabim: 10 רכבים שולחים פקודות קוליות לקצה של 32 ליבות; חלק מהן עובר לענן |
| זרועות | קו בסיס (30% הסטה, ללא פענוח ספקולטיבי) והמוצעת (4.1% הסטה, ענף ענן ספקולטיבי, אימות 2-מתוך-3, טעינת מתאם) |
| הרצה קנונית | 300 שכפולים x 3 תרחישים x 2 זרועות; ‎`output/results.json`‎, ‎`output/raw_replicas.jsonl`‎ |
| בחינה מחדש | E1 עד E8 (10 עד 100 שכפולים לנקודה); ‎`analysis/resultados/sumario.json`‎ |
| חותם | ‎`runs/<timestamp>/`‎ עם ‎`manifest.json`‎, ‎`checksums.sha256`‎, ‎`pip-freeze.txt`‎, ‎`run.log`‎ |
| סביבה | Python 3.14.10, ‎`requirements.lock`‎ (חתום); ה־CI מתקין עם ‎`--require-hashes`‎ |

## התחלה מהירה

<div dir="ltr">

```bash
git clone https://github.com/ulissesflores/cellular-inference-mesh.git
cd cellular-inference-mesh
python3.14 -m venv .venv && . .venv/bin/activate
pip install --require-hashes --no-deps -r .github/requirements/ci.txt
python run_all.py --verify-seal "$(ls -d runs/*/ | tail -1)"
python run_all.py                    # Track 1, minutes: hashes, equivalence, tests; seals a new runs/<timestamp>/
python run_all.py --full --workers 13 # Track 2, about 35 min with 13 processes: reruns everything: canonical outputs and `sumario.json` byte-identical, slope log equal as text, E1 to E8 equal in value
```

</div>

סוף הפלט הצפוי של הבדיקה הראשונה:

<div dir="ltr">

```text
seal 20261222T230416Z: 66 files, 0 mismatches, chain_head 156df4a7f4611a165d03bd403934ef4396080cdca19501405cbd32cc55002745
```

</div>

ללא התקנה מקומית: [פתיחת מחברת השחזור ב־Colab](https://colab.research.google.com/github/ulissesflores/cellular-inference-mesh/blob/main/colab/replication.ipynb)
(**Runtime -> Run all**). קונטיינר: ‎`docker build -t cellular-inference-mesh:0.4.1 . && docker run --rm cellular-inference-mesh:0.4.1`‎.

## תוצאות

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/results-he-dark.svg">
  <img src="assets/brand/results-he-light.svg" width="100%" alt="השהיית p99 מול שיעור ההסטה לענן, מ־0 עד 100%, לשתי הזרועות: ה־p99 של קו הבסיס עולה מכ־1,580 ms ל־1,840 ms ככל ששיעור ההסטה גדל, וה־p99 של המוצעת יורד מכ־1,590 ms ל־1,390 ms; המיתר בין שני הקצוות (משוואה 4 במאמר) מוצג בקו מקווקו">
</picture>

| מדד (n = 300 שכפולים, רווח של 95%) | קו בסיס | מוצעת | יחס |
|---|---:|---:|---:|
| השהיית p99, נומינלית | 1,740.06 ± 0.55 ms | 1,576.04 ± 0.97 ms | ‎1.10x‎ |
| שיעור ההסטה לענן | 29.95% ± 0.03% | 4.10% ± 0.01% | ‎7.30x‎ |
| עלות ענן לשכפול (1,800 s) | US$ 0.08085 ± 0.00009 | US$ 0.00410 ± 0.00001 | ‎19.74x‎ |
| השהיית p99, חלוקה | 1,798.93 ms | 1,588.21 ms | ‎1.13x‎ |

| שאלה (חבילת הניתוח) | נמדד |
|---|---|
| ניצול הקצה בעומס הקנוני | 59.5% (קו בסיס), 73.9% (מוצעת); הזרוע המוצעת עם 4.1% הסטה ב־2.4, 2.6 ו־2.8 פקודות לשנייה לכל רכב: ‎88.7%‎, ‎96.3%‎ ו־‎99.9%‎ (E3, ‏10 שחזורים לכל נקודה) |
| חלק ה־p99 שהוא תור | 0.2 ms (קו בסיס), 25 ms (מוצעת, 1.6%): הפרשי ממוצעים לא מזווגים; מזווגים על 20 הזרעים המשותפים להרצה ללא תור הם ‎−0.6 ± 2.9 ms‎ (לא ניתן להבחין מאפס) ו־‎+23.1 ± 4.5 ms‎ (רווח סמך 95%) |
| p99 של קו הבסיס, הסטה 30% -> 4.1% | ‎−127 ms (± 6) |
| p99 של המוצעת, הסטה 30% -> 4.1% | ‎+44 ms (± 5) |
| ההפרש נטו בין התאים הקנוניים | ‎−162.9 ms = ‎−230.5 (ענן ספקולטיבי) + 22.2 (אימות) + 1.8 (מתאם) + 43.7 (שיעור הסטה נמוך יותר); החלקים המעוגלים מסתכמים ב־‎−162.8 |
| ריווי אמיתי, מוצעת, הסטה של 4.1% / 10% / 30% | p99 3,813 / 2,274 / 1,571 ms |

העלות היא לשכפול של 1,800 שניות מדומות, לא לפקודה. לארכיטקטורה המתועדת ב־
[‎`docs/algorithm.md`‎](docs/algorithm.md) יש תשע טכניקות; שלוש מהן משנות את ההשהיה המדומה (פענוח ספקולטיבי,
אימות 2-מתוך-3, טעינת מתאם).

## מה נטען ומה אינו נטען

| נטען | לא נטען | קפוא |
|---|---|---|
| הסימולטור משחזר את ‎`output/results.json`‎ ואת ‎`output/raw_replicas.jsonl`‎ בייט־בייט. נרשם ב־macOS (arm64): פלטים שנוצרו עם CPython 3.14.4 שוחזרו עם 3.14.10 (המאמר, סעיף 6.1; הריצה החתומה); אין רישום ריצה במערכות הפעלה או במעבדים אחרים; ה־CI מריץ את החותם ואת הבדיקות, לא ‎`--full`‎ | שמספר כלשהו מתאר צי אמיתי: הפרמטרים לקוחים מהספרות ולענן המדומה אין מגבלת קיבולת או תור | ‎`output/results.json`‎, ‎`output/raw_replicas.jsonl`‎, ‎`analysis/resultados/*.json`‎ |
| בסימולטור ה־p99 מגיב לשיעור ההסטה, וההסבר בריווי אינו נתמך | שמשפט פארטו או החסמים האנליטיים ב־‎`docs/`‎ אומתו מחדש | ‎`src/`‎ (SHA-256 ב־‎`output/experiment_provenance.json`‎; ‎`src/__init__.py`‎ עדיין מציין 0.3.2 כדי שהגיבובים הרשומים יישארו תקפים) |
| המספרים בתקציר, בטבלאות ובתוצאות של המאמר שווים לנתונים הקפואים, מעוגלים כפי שהודפסו | שלקובץ ההשערות יש חותמת זמן ציבורית: תאריכו מוצהר על ידי המחבר | ‎`analysis/HIPOTESES-ANTES-DE-E2-E3.md`‎ (SHA-256 מודפס במאמר) |

הקוד, הבדיקות והאיורים של ‎0.3.x‎, שנשמרו ללא שינוי, מזכירים את Addverb ואת כלי הרכב Zippy שלה: קו הבסיס של ‎0.3.x‎ עוצב לפי התיאורים הציבוריים של החברה, שאינם מפרסמים מדדי השהיה, ושיעור ההסטה לענן של 30% הוא קלט קבוע בקוד. היכן שהקבצים האלה כותבים "empirical", המספרים הם הקלט הזה או מדידות בסימולטור הזה; לא נעשה שימוש בשום נתון של החברה.

## שלמות

‎`python run_all.py --verify-seal runs/<timestamp>`‎ מחשב מחדש את ‎`checksums.sha256`‎ (קוד, בדיקות, ניתוח, פלטים
חתומים, הקפאת החבילות של ההרצה) ואת ה־‎`chain_head`‎ של ‎`manifest.json`‎, ומנקב כל קובץ ששונה. שני החותמות (תוצאות
שאפשר לגזור מחדש לעומת ראיות קפואות) ומה שאי אפשר להריץ מחדש מפורטים ב־
[‎`REPRODUCIBILITY.md`‎](REPRODUCIBILITY.md). קבצים שאינם יכולים לשאת כותרת בלי לשבור גיבוב רשום מתועדים ב־
[‎`docs/code-reference.md`‎](docs/code-reference.md); החלטות התכנון נמצאות ב־[‎`docs/adr/`‎](docs/adr/).

## מבנה

<div dir="ltr">

```text
cellular-inference-mesh/
  run_all.py            single entry point: verify, test, (--full) rerun, seal
  REPRODUCIBILITY.md    two seals, two tracks, what cannot be re-run
  src/                  the simulator (hash-locked, version 0.3.2 code)
  analysis/             instrumentation, experiments E1-E8, figures, hypotheses, results
  output/               canonical results of the 0.3.x run
  runs/<timestamp>/     sealed run record
  tests/                pytest: math, simulation, integrity, headline and table numbers of the article
  scripts/              provenance, hash table, Pareto enumeration, conjecture plot
  docs/                 algorithm, theorem, proofs, conjecture (annotated), code reference, ADRs
  colab/                replication notebook
  assets/               README artwork (by code) and the terminal recording
  .github/              CI, CodeQL, Scorecard, Dependabot, hash-pinned requirements
```

</div>

## מחבר

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img src="assets/brand/lab-lockup-light.png" height="44" alt="Codex Hash Research Laboratory">
</picture>

**Carlos Ulisses Flores**, Codex Hash Research Laboratory ·
[![ORCID](https://img.shields.io/badge/ORCID-0000--0002--6034--7765-a6ce39?logo=orcid&logoColor=white)](https://orcid.org/0000-0002-6034-7765)
[![Lattes](https://img.shields.io/badge/Lattes-6905246706890561-blue)](https://lattes.cnpq.br/6905246706890561)
[![Website](https://img.shields.io/badge/web-ulissesflores.com-black)](https://ulissesflores.com) ·
[העמוד של מאגר זה](https://ulissesflores.com/he/repositorios/cellular-inference-mesh)

דיווחי אבטחה: [טופס פרטי להודעת אבטחה](https://github.com/ulissesflores/cellular-inference-mesh/security/advisories/new) ([‎`SECURITY.md`‎](SECURITY.md)).

## ציטוט

יש לצטט את התוכנה לפי **DOI המושג** שלה, שמפנה תמיד לגרסה העדכנית ביותר; לכל release יש גם DOI משלו לגרסה. למאמר
יש רשומה משלו והוא מצוטט בנפרד. הקובץ [‎`CITATION.cff`‎](CITATION.cff) מזין את הכפתור "Cite this repository" של GitHub.

<div dir="ltr">

העץ נמצא בגרסה 0.4.1. הגרסאות שהופקדו וה־DOI שלהן מפורטים ב[רשומת Zenodo](https://doi.org/10.5281/zenodo.20108648).

```bibtex
@software{flores_cellular_inference_mesh,
  author    = {Flores, Carlos Ulisses},
  title     = {{Cellular Inference Mesh: discrete-event simulator of edge-cloud LLM
               inference and the re-examination of its saturation conjecture}},
  publisher = {Zenodo},
  version   = {0.4.1},
  doi       = {10.5281/zenodo.20108648},
  url       = {https://doi.org/10.5281/zenodo.20108648}
}
```

```bibtex
@techreport{flores_fallback_p99_2026_en,
  author      = {Flores, Carlos Ulisses},
  title       = {{What the fallback rate moves in the p99 of a simulated edge--cloud inference mesh}},
  institution = {Codex Hash Research Laboratory},
  type        = {Codex Hash Research Report},
  number      = {2026-09},
  year        = {2026},
  doi         = {10.5281/zenodo.25514767},
  url         = {https://doi.org/10.5281/zenodo.25514767}
}

@techreport{flores_fallback_p99_2026_pt,
  author      = {Flores, Carlos Ulisses},
  title       = {{O que a taxa de conting{\^e}ncia move no p99 de uma malha de infer{\^e}ncia borda-nuvem simulada}},
  institution = {Codex Hash Research Laboratory},
  type        = {Codex Hash Research Report},
  number      = {2026-09},
  year        = {2026},
  language    = {portuguese},
  doi         = {10.5281/zenodo.25514743},
  url         = {https://doi.org/10.5281/zenodo.25514743}
}
```

</div>

## רישיון

קוד תחת [‎Apache-2.0‎](LICENSE); נתונים, איורים וטקסט תחת [CC BY 4.0](LICENSES/CC-BY-4.0.txt); סימן המעבדה אינו מורשה
([‎`NOTICE`‎](NOTICE), [‎`REUSE.toml`‎](REUSE.toml)).

## מקורות עוגן

<div dir="ltr">

- Dean, J., & Barroso, L. A. (2013). The tail at scale. *Communications of the ACM, 56*(2), 74–80. https://doi.org/10.1145/2408776.2408794
- Leviathan, Y., Kalman, M., & Matias, Y. (2023). Fast inference from transformers via speculative decoding. *Proceedings of the 40th International Conference on Machine Learning* (PMLR Vol. 202, pp. 19274–19286). https://proceedings.mlr.press/v202/leviathan23a.html
- Patel, P., Choukse, E., Zhang, C., Shah, A., Goiri, Í., Maleki, S., & Bianchini, R. (2024). Splitwise: Efficient generative LLM inference using phase splitting. *2024 ACM/IEEE 51st Annual International Symposium on Computer Architecture (ISCA)* (pp. 118–132). IEEE. https://doi.org/10.1109/ISCA59077.2024.00019
- Rose, S., Borchert, O., Mitchell, S., & Connelly, S. (2020). *Zero trust architecture* (NIST SP 800-207). https://doi.org/10.6028/NIST.SP.800-207
- Shapley, L. S. (1953). A value for *n*-person games. In H. W. Kuhn & A. W. Tucker (Eds.), *Contributions to the theory of games* (Vol. 2, pp. 307–318). Princeton University Press. https://doi.org/10.1515/9781400881970-018
- van der Ham, R. (2018). salabim: Discrete event simulation and animation in Python. *Journal of Open Source Software, 3*(27), Article 767. https://doi.org/10.21105/joss.00767

</div>

</div>
