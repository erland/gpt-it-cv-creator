#!/usr/bin/env python3
"""Verify the canonical packages and CV-specific regression gates."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile
import yaml
import jsonschema

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--version", required=True)
    parser.add_argument("--prebuilt", action="store_true")
    args = parser.parse_args()
    root = Path(args.project_root).resolve()
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    gates = {}
    def run(name, script, *args, cwd=root):
        proc = subprocess.run([sys.executable, str(root / "scripts" / script), *args], cwd=cwd, env=env, text=True, capture_output=True)
        gates[name] = {"passed": proc.returncode == 0, "output": proc.stdout + proc.stderr}
        print(name, "PASS" if proc.returncode == 0 else "FAIL", proc.stdout, proc.stderr)
        if proc.returncode:
            raise RuntimeError(name)
    try:
        if any((root / name).exists() for name in ("workspace", "deliverables")):
            raise RuntimeError("Build only in a clean source checkout, never in a candidate workspace")
        # Lint a clean isolated source snapshot with the initial state materialized.
        # The real user workspace is never created, overwritten, or included in the release.
        with tempfile.TemporaryDirectory() as tmp:
            snapshot = Path(tmp) / "source"
            shutil.copytree(root, snapshot, ignore=shutil.ignore_patterns(".git","build","dist","__pycache__","workspace","deliverables"), dirs_exist_ok=True)
            (snapshot / "workspace").mkdir()
            shutil.copyfile(snapshot / "knowledge/workspace-template/workflow-state.yaml", snapshot / "workspace/workflow-state.yaml")
            run("canonical_lint", "lint_gpt_project.py", "--project-root", str(snapshot))
        status = yaml.safe_load((root / "project-status.yaml").read_text())
        schema = json.loads((root / "schemas/project-status.schema.json").read_text())
        jsonschema.Draft202012Validator(schema).validate(status)
        gates["project_status_schema"] = {"passed": True}
        run("model_robustness", "validate_model_robustness.py", "--project-root", str(root))
        run("eval_definitions", "validate_it_cv_evals.py", "--project-root", str(root))
        run("cv_engine_selftest", "selftest.py")
        if not args.prebuilt:
            run("build", "build_distributions.py", "--project-root", str(root), "--version", args.version)
        run("distribution_validation", "validate_distributions.py", "--project-root", str(root))
        run("generated_delivery", "validate_generated_delivery.py", "--project-root", str(root), "--version", args.version, "--require-current-targets")
        dist = root / "dist"
        for line in (dist / "SHA256SUMS.txt").read_text().splitlines():
            digest, name = line.split(maxsplit=1)
            assert hashlib.sha256((dist/name.strip()).read_bytes()).hexdigest() == digest, name
        gates["checksums"] = {"passed": True}
        with tempfile.TemporaryDirectory() as tmp:
            with zipfile.ZipFile(dist / f"it-cv-creator-engine-{args.version}.zip") as z:
                z.extractall(tmp)
            engine = Path(tmp)
            manifest = json.loads((engine / "engine-package.json").read_text())
            for name, digest in manifest["files"].items():
                assert hashlib.sha256((engine/name).read_bytes()).hexdigest() == digest, name
            subprocess.run([sys.executable, str(engine / manifest["entrypoint"])], check=True, env=env)
        gates["packaged_engine"] = {"passed": True}
    except Exception as exc:
        gates["failure"] = {"passed": False, "output": str(exc)}
    report = {"version": args.version, "structural_verification": "passed" if all(g["passed"] for g in gates.values()) else "failed",
              "host_acceptance": "not_tested", "release_approval": "pending_host_acceptance", "gates": gates}
    (root/"reports").mkdir(exist_ok=True)
    (root/"reports/release-readiness.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n")
    return 0 if report["structural_verification"] == "passed" else 1

if __name__ == "__main__":
    sys.exit(main())
