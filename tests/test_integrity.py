# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Seal integrity: the source, canonical outputs and instrumentation match what the article cites.

Purpose
-------
Check source and output hashes, the shape of the replicate file, one rerun replicate per arm and the
equivalence of the instrumented E1 rows.

Inputs
------
``src/``, ``output/experiment_provenance.json``, ``output/results.json``,
``output/raw_replicas.jsonl`` and ``analysis/resultados/E1.json``.

Outputs
-------
Pass or fail under pytest.

Usage
-----
::

    python -m pytest tests/test_integrity.py

Status
------
Part of the test suite of the repository that the companion article (Codex Hash Research Report 2026-09) cites.

Author: Carlos Ulisses Flores (Codex Hash Research Laboratory), ORCID https://orcid.org/0000-0002-6034-7765. Repository: https://github.com/ulissesflores/cellular-inference-mesh
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from src.config import ExperimentConfig
from src.simulation import run_replica

ROOT = Path(__file__).resolve().parent.parent
PROV = json.loads((ROOT / "output" / "experiment_provenance.json").read_text(encoding="utf-8"))


def _sha(path: Path) -> str:
    """Return the SHA-256 hex digest of a file.

    Parameters
    ----------
    path : Path
        File to hash.

    Returns
    -------
    str
        Hex digest.
    """
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_source_hashes_unchanged():
    """The five ``src/`` files keep the SHA-256 that experiment_provenance.json (v0.3.2) declares."""
    assert set(PROV["source_files_sha256"]) == {
        "__init__.py",
        "config.py",
        "simulation.py",
        "main.py",
        "report.py",
    }
    for name, digest in PROV["source_files_sha256"].items():
        assert _sha(ROOT / "src" / name) == digest, name


def test_canonical_outputs_sealed():
    """results.json and raw_replicas.jsonl keep the hashes printed in Section 6.1 of the article."""
    assert (
        _sha(ROOT / "output" / "results.json")
        == "5fd8724c627cfa94c4631428cf085e64a9defa123d1d3cc488f61d81af8b5f2c"
    )
    assert (
        _sha(ROOT / "output" / "raw_replicas.jsonl")
        == "3a61144775eed7b173b2c8e9e751e8c2088013512085dd0bb2936cfce427cf5e"
    )
    assert PROV["results_sha256"] == _sha(ROOT / "output" / "results.json")
    assert PROV["raw_replicas_sha256"] == _sha(ROOT / "output" / "raw_replicas.jsonl")


def test_raw_replicas_shape():
    """1,800 replicates: 300 for each of 3 scenarios and 2 arms."""
    rows = [
        json.loads(line)
        for line in (ROOT / "output" / "raw_replicas.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
    ]
    assert len(rows) == 1800
    keys = {r["key"] for r in rows}
    assert keys == {
        f"{a}__{s}" for a in ("baseline", "proposed") for s in ("nominal", "partition", "burst")
    }


def test_replica_matches_sealed_row():
    """One replica rerun (seed 42, 1800 s, baseline and proposed) equals its row in raw_replicas.jsonl."""
    rows = [
        json.loads(line)
        for line in (ROOT / "output" / "raw_replicas.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
    ]
    for key, proposed in (("baseline__nominal", False), ("proposed__nominal", True)):
        ref = {k: v for k, v in next(r for r in rows if r["key"] == key).items() if k != "key"}
        cfg = ExperimentConfig(scenario="nominal", sim_duration_s=1800.0, seed=42)
        assert run_replica(cfg, proposed, 42) == ref


def test_instrumentation_equals_package_on_sealed_e1():
    """analysis/resultados/E1.json (instrumented, 200 replicates) equals the package rows replicate by replicate."""
    e1 = json.loads((ROOT / "analysis" / "resultados" / "E1.json").read_text(encoding="utf-8"))
    raw = [
        json.loads(line)
        for line in (ROOT / "output" / "raw_replicas.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
    ]
    assert len(e1) == 200
    pairs = (
        ("p99_ms", "p99_ms"),
        ("p50_ms", "p50_ms"),
        ("p95_ms", "p95_ms"),
        ("fb_obs", "fallback_rate"),
        ("little_w_s", "little_w_s"),
        ("little_l", "little_l"),
        ("n_completed", "n_completed"),
    )
    for arm in ("baseline", "proposed"):
        ref = [r for r in raw if r["key"] == f"{arm}__nominal"]
        for r in (x for x in e1 if x["arm"] == arm):
            q = ref[r["seed"] - 42]
            assert all(r[a] == q[b] for a, b in pairs), (arm, r["seed"])
