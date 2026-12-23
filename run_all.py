#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Single entry point: verify the sealed artefacts, run the tests, optionally re-derive everything.

Purpose
-------
Two tracks (see REPRODUCIBILITY.md):

* default (Track 1, minutes): source and sealed-output hashes, instrumentation equivalence
  and the pytest suite.
* ``--full`` (Track 2, 35 minutes to one hour depending on ``--workers``): also reruns the canonical Monte-Carlo (300
  replicates x 3 scenarios x 2 arms x 1800 s, seed 42) and the analysis experiments E1 to E8
  (plus E1b), recomputes ``sumario.json`` and the slope log, and requires every regenerated
  value to equal the committed one (``sumario.json`` and the slope log byte for byte).

Inputs
------
``src/``, ``tests/``, ``analysis/`` and ``output/`` of the repository.

Outputs
-------
Every invocation seals itself in ``runs/<timestamp>/`` with ``manifest.json`` (environment,
verbatim package freeze, commands, seeds, stage fraction), ``checksums.sha256``,
``pip-freeze.txt`` and ``run.log``. ``--verify-seal`` only recomputes the checksums.
Exit code 0 only if every exercised stage passed (or the seal verifies).

Usage
-----
::

    python run_all.py [--full] [--workers N]
    python run_all.py --verify-seal runs/<timestamp>

Status
------
Reproduction driver of the repository that the companion article (Codex Hash Research Report 2026-09) cites; writes the seals in runs/.

Author: Carlos Ulisses Flores (Codex Hash Research Laboratory), ORCID https://orcid.org/0000-0002-6034-7765. Repository: https://github.com/ulissesflores/cellular-inference-mesh
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import multiprocessing as mp
import os
import platform
import subprocess
import sys
import tempfile
import time
from datetime import UTC, datetime
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROV = ROOT / "output" / "experiment_provenance.json"
RES = ROOT / "analysis" / "resultados"
SCHEMA = "cim-run-manifest/1"
PACKAGE_VERSION = "0.4.1"
CANONICAL_SEED = 42
EXPERIMENTS = ("E1", "E1b", "E2", "E3", "E4", "E5", "E6", "E7", "E8")
# Stages that exist in the pipeline, in order; a run reports exercised/existing.
STAGES = (
    "source-hashes",
    "sealed-outputs",
    "instrumentation-equivalence",
    "pytest",
    "canonical-rerun",
    "analysis-rerun",
    "summary-recompute",
    "slopes-recompute",
    "equivalence-rerun",
)


def sha256(path: Path) -> str:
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
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


class Run:
    """Collect the commands, stage verdicts and log of one invocation."""

    def __init__(self, workdir: Path) -> None:
        """Start an empty record.

        Parameters
        ----------
        workdir : Path
            Temporary directory, shown as ``<tmp>`` in the recorded commands.
        """
        self.commands: list[dict] = []
        self.stages: dict[str, dict] = {}
        self.log: list[str] = []
        self.workdir = workdir

    def say(self, msg: str) -> None:
        """Print a line and keep it for ``run.log``.

        Parameters
        ----------
        msg : str
            Line to print.
        """
        print(msg, flush=True)
        self.log.append(msg)

    def cmd(
        self, name: str, argv: list[str], cwd: Path, env_extra: dict | None = None
    ) -> tuple[int, str]:
        """Run a command and record its portable argv, return code and duration.

        Parameters
        ----------
        name : str
            Label of the command.
        argv : list of str
            Command line.
        cwd : Path
            Working directory inside the repository.
        env_extra : dict, optional
            Extra environment variables.

        Returns
        -------
        tuple of (int, str)
            Return code and concatenated stdout and stderr.
        """
        env = {**os.environ, **(env_extra or {})}
        t0 = time.time()
        proc = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, check=False)
        secs = round(time.time() - t0, 1)
        shown = [
            "python" if a == sys.executable else a.replace(str(self.workdir), "<tmp>") for a in argv
        ]
        self.commands.append(
            {
                "name": name,
                "argv": shown,
                "cwd": str(cwd.relative_to(ROOT)) or ".",
                "env": {
                    k: v.replace(str(self.workdir), "<tmp>") for k, v in (env_extra or {}).items()
                },
                "returncode": proc.returncode,
                "seconds": secs,
            }
        )
        out = proc.stdout + proc.stderr
        self.say(f"  $ {' '.join(shown)}  -> rc={proc.returncode} in {secs}s")
        return proc.returncode, out

    def stage(self, name: str, ok: bool, detail: str) -> bool:
        """Record the verdict of a stage.

        Parameters
        ----------
        name : str
            Stage name.
        ok : bool
            Whether it passed.
        detail : str
            Evidence line.

        Returns
        -------
        bool
            The value of ``ok``.
        """
        self.stages[name] = {"ok": ok, "detail": detail}
        self.say(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
        return ok


def package_freeze() -> list[str]:
    """List every installed distribution in ``pip freeze`` format, without needing pip.

    Returns
    -------
    list of str
        Sorted ``name==version`` entries.
    """
    rows = sorted(
        {
            f"{d.metadata['Name']}=={d.version}"
            for d in metadata.distributions()
            if d.metadata["Name"]
        },
        key=str.lower,
    )
    return rows


def sealed_files() -> list[Path]:
    """List the files whose bytes the seal covers (not docs or metadata).

    Returns
    -------
    list of Path
        Code, tests, analysis, requirements, project file and sealed outputs.
    """
    files = [ROOT / "run_all.py", ROOT / "requirements.txt", ROOT / "pyproject.toml"]
    for sub in ("src", "tests", "analysis", "scripts"):
        files += [
            p for p in (ROOT / sub).rglob("*") if p.is_file() and "__pycache__" not in p.parts
        ]
    files += [
        ROOT / "output" / n
        for n in ("results.json", "raw_replicas.jsonl", "experiment_provenance.json")
    ]
    skip = {RES / "E1b.json"}  # 28 MB, regenerated by --full, never committed
    return sorted(p for p in set(files) if p.is_file() and p not in skip and p.suffix != ".pyc")


def write_checksums(rundir: Path) -> str:
    """Write ``checksums.sha256`` for the sealed files plus the freeze and log of the run.

    Parameters
    ----------
    rundir : Path
        Run directory.

    Returns
    -------
    str
        Chain head (SHA-256 of the checksum file contents).
    """
    lines = [f"{sha256(p)}  {p.relative_to(ROOT).as_posix()}" for p in sealed_files()]
    for name in ("pip-freeze.txt", "run.log"):
        lines.append(f"{sha256(rundir / name)}  {(rundir / name).relative_to(ROOT).as_posix()}")
    text = "\n".join(lines) + "\n"
    (rundir / "checksums.sha256").write_text(text, encoding="utf-8")
    return hashlib.sha256(text.encode()).hexdigest()


def verify_seal(rundir: Path) -> int:
    """Recompute every checksum listed in a run and its chain head.

    Parameters
    ----------
    rundir : Path
        Run directory.

    Returns
    -------
    int
        0 if everything matches, 1 otherwise.
    """
    text = (rundir / "checksums.sha256").read_text(encoding="utf-8")
    bad = 0
    for line in text.splitlines():
        digest, rel = line.split("  ", 1)
        path = ROOT / rel
        if not path.is_file() or sha256(path) != digest:
            print(f"MISMATCH {rel}")
            bad += 1
    manifest = json.loads((rundir / "manifest.json").read_text(encoding="utf-8"))
    head = hashlib.sha256(text.encode()).hexdigest()
    if manifest["provenance"]["chain_head"] != head:
        print("MISMATCH chain_head")
        bad += 1
    print(
        f"seal {rundir.name}: {len(text.splitlines())} files, {bad} mismatches, chain_head {head}"
    )
    return 1 if bad else 0


def check_fast(run: Run) -> None:
    """Run the Track 1 stages: hashes, equivalence and tests.

    Parameters
    ----------
    run : Run
        Record of the invocation.
    """
    prov = json.loads(PROV.read_text(encoding="utf-8"))
    bad = [n for n, h in prov["source_files_sha256"].items() if sha256(ROOT / "src" / n) != h]
    run.stage(
        "source-hashes",
        not bad,
        f"{len(prov['source_files_sha256'])} src files vs experiment_provenance.json; diverging: {bad}",
    )
    bad = [
        n
        for n, key in (
            ("results.json", "results_sha256"),
            ("raw_replicas.jsonl", "raw_replicas_sha256"),
        )
        if sha256(ROOT / "output" / n) != prov[key]
    ]
    run.stage(
        "sealed-outputs",
        not bad,
        f"results.json and raw_replicas.jsonl vs provenance; diverging: {bad}",
    )
    rc, out = run.cmd(
        "instrumentation-equivalence", [sys.executable, "verifica_E1.py"], ROOT / "analysis"
    )
    run.stage(
        "instrumentation-equivalence",
        rc == 0 and "divergentes=0" in out,
        out.strip().splitlines()[-1] if out.strip() else "no output",
    )
    rc, out = run.cmd(
        "pytest",
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-o", "addopts=", "-q"],
        ROOT,
    )
    run.stage("pytest", rc == 0, out.strip().splitlines()[-1] if out.strip() else "no output")


def same_rows(regen: Path, committed: Path) -> bool:
    """Tell whether every row of a regenerated file carries the committed keys with equal values.

    E1 to E4 were written by an earlier revision of ``experimentos.py`` that did not record the
    ``mods`` field; regenerated rows may carry it. Values must still be identical, key by key.

    Parameters
    ----------
    regen : Path
        Regenerated JSON file.
    committed : Path
        Committed JSON file.

    Returns
    -------
    bool
        True if the rows agree.
    """
    new, old = (
        json.loads(regen.read_text(encoding="utf-8")),
        json.loads(committed.read_text(encoding="utf-8")),
    )

    def eq(x: object, y: object) -> bool:
        # NaN (empty branch at 0% fallback) is not equal to itself: compare as "both NaN"
        """Compare two values, treating two NaN as equal.

        Parameters
        ----------
        x, y : object
            Values to compare.

        Returns
        -------
        bool
            True if equal.
        """
        return x == y or (
            isinstance(x, float) and isinstance(y, float) and math.isnan(x) and math.isnan(y)
        )

    return len(new) == len(old) and all(
        all(k in n and eq(n[k], v) for k, v in o.items()) for n, o in zip(new, old)
    )


def check_full(run: Run, workers: int, tmp: Path) -> None:
    """Run the Track 2 stages: regenerate the canonical run and the analysis and require identity.

    Parameters
    ----------
    run : Run
        Record of the invocation.
    workers : int
        Number of worker processes.
    tmp : Path
        Temporary output directory.
    """
    prov = json.loads(PROV.read_text(encoding="utf-8"))
    canon = tmp / "canonical"
    rc, out = run.cmd(
        "canonical-rerun",
        [
            sys.executable,
            "-m",
            "src.main",
            "--replicates",
            "300",
            "--duration",
            "1800",
            "--workers",
            str(workers),
            "--output-dir",
            str(canon),
        ],
        ROOT,
    )
    got = {
        n: sha256(canon / n)
        for n in ("results.json", "raw_replicas.jsonl")
        if (canon / n).is_file()
    }
    same = (
        got.get("results.json") == prov["results_sha256"]
        and got.get("raw_replicas.jsonl") == prov["raw_replicas_sha256"]
    )
    run.stage(
        "canonical-rerun",
        rc == 0 and same,
        f"results.json {got.get('results.json')}; raw_replicas.jsonl {got.get('raw_replicas.jsonl')}",
    )

    regen = tmp / "analysis"
    regen.mkdir()
    env = {"CIM_RESULTS_DIR": str(regen), "WORKERS": str(workers)}
    rcs, shas = [], {}
    for e in EXPERIMENTS:
        rc, _ = run.cmd(
            f"analysis-{e}", [sys.executable, "experimentos.py", e], ROOT / "analysis", env
        )
        rcs.append(rc)
        shas[e] = sha256(regen / f"{e}.json") if (regen / f"{e}.json").is_file() else None
    diff = [
        e
        for e in EXPERIMENTS
        if e != "E1b" and not same_rows(regen / f"{e}.json", RES / f"{e}.json")
    ]
    run.stage(
        "analysis-rerun",
        not any(rcs) and not diff,
        f"{len(EXPERIMENTS)} experiments regenerated; E1b sha256 {shas['E1b']}; rows differing from committed (values, key by key): {diff}",
    )

    rc, _ = run.cmd(
        "summary-recompute",
        [sys.executable, "analisar.py"],
        ROOT / "analysis",
        {"CIM_RESULTS_DIR": str(regen)},
    )
    same = (regen / "sumario.json").is_file() and sha256(regen / "sumario.json") == sha256(
        RES / "sumario.json"
    )
    run.stage(
        "summary-recompute",
        rc == 0 and same,
        "sumario.json regenerated from E1-E8 and E1b, byte-identical to the committed file"
        if same
        else "sumario.json differs",
    )

    rc, out = run.cmd(
        "slopes-recompute",
        [sys.executable, "inclinacoes_e_estimador.py"],
        ROOT / "analysis",
        {"CIM_RESULTS_DIR": str(regen)},
    )
    same = out.strip() == (RES / "inclinacoes_e_estimador.log").read_text(encoding="utf-8").strip()
    run.stage(
        "slopes-recompute",
        rc == 0 and same,
        "Equation (3) slopes and percentile-estimator log identical to the committed log"
        if same
        else "log differs",
    )

    rc, out = run.cmd(
        "equivalence-rerun", [sys.executable, "verifica_equivalencia.py", "2"], ROOT / "analysis"
    )
    run.stage(
        "equivalence-rerun",
        rc == 0 and "divergentes=0" in out,
        out.strip().splitlines()[-1] if out.strip() else "no output",
    )


def main() -> int:
    """Parse arguments, run the stages, seal the run and return the exit code.

    Returns
    -------
    int
        Process exit code.
    """
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--full",
        action="store_true",
        help="Track 2: also rerun the canonical Monte-Carlo and E1-E8",
    )
    ap.add_argument("--workers", type=int, default=max(1, mp.cpu_count() - 2))
    ap.add_argument(
        "--verify-seal",
        type=Path,
        metavar="RUNDIR",
        help="recompute the checksums of an existing sealed run",
    )
    args = ap.parse_args()
    if args.verify_seal:
        return verify_seal(args.verify_seal.resolve())

    started = datetime.now(UTC)
    stamp = started.strftime("%Y%m%dT%H%M%SZ")
    rundir = ROOT / "runs" / stamp
    rundir.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix="cim-run-") as td:
        tmp = Path(td)
        run = Run(tmp)
        run.say(
            f"cellular-inference-mesh {PACKAGE_VERSION}  run {stamp}  mode={'full' if args.full else 'fast'}"
        )
        check_fast(run)
        if args.full:
            check_full(run, args.workers, tmp)

    exercised = [s for s in STAGES if s in run.stages]
    ok = all(v["ok"] for v in run.stages.values())
    run.say(f"stages exercised {len(exercised)}/{len(STAGES)}; verdict {'PASS' if ok else 'FAIL'}")
    freeze = package_freeze()
    (rundir / "pip-freeze.txt").write_text("\n".join(freeze) + "\n", encoding="utf-8")
    (rundir / "run.log").write_text("\n".join(run.log) + "\n", encoding="utf-8")
    head = write_checksums(rundir)
    git = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=False
    ).stdout.strip()
    dirty = bool(
        subprocess.run(
            ["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True, check=False
        ).stdout.strip()
    )
    manifest = {
        "schema": SCHEMA,
        "package_version": PACKAGE_VERSION,
        "mode": "full" if args.full else "fast",
        "started_utc": started.isoformat(timespec="seconds"),
        "finished_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "verdict": "PASS" if ok else "FAIL",
        "stages": {
            "existing": len(STAGES),
            "exercised": len(exercised),
            "fraction": f"{len(exercised)}/{len(STAGES)}",
            "detail": run.stages,
        },
        "environment": {
            "python": platform.python_version(),
            "implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "machine": platform.machine(),
            "cpu_count": os.cpu_count(),
            "workers": args.workers,
            "pip_freeze": freeze,
        },
        "pip_freeze": freeze,
        "seeds": {
            "canonical": CANONICAL_SEED,
            "replicate_seed": "canonical + replicate index (src/main.py); analysis experiments use 42 + index",
        },
        "commands": run.commands,
        "git": {"base_commit": git, "working_tree_modified": dirty},
        "provenance": {
            "chain_head": head,
            "scope": "src, tests, analysis, scripts, run_all.py, requirements, pyproject, sealed outputs, this run's freeze and log",
        },
    }
    (rundir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"sealed: {rundir.relative_to(ROOT)}  chain_head {head}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
