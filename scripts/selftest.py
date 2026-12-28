#!/usr/bin/env python3
"""Exercise all CV runtime scripts with synthetic data; no real person data."""
import hashlib
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        shutil.copytree(ROOT / "knowledge/workspace-template", root / "workspace")
        shutil.copytree(ROOT / "knowledge/deliverables-template", root / "deliverables")
        def run(script, *args, expected=0):
            proc = subprocess.run([sys.executable, str(ROOT / "scripts" / (script + ".py")), *args], cwd=root, capture_output=True, text=True)
            if (proc.returncode == 0) != (expected == 0):
                raise RuntimeError(f"{script}: {proc.stdout}{proc.stderr}")
            print(f"PASS: {script} expected {'success' if expected == 0 else 'rejection'}")
        run("validate_cv_workspace")
        state = root / "workspace/workflow-state.yaml"
        data = yaml.safe_load(state.read_text())
        data["workflow"]["current_phase"] = "deep_research"
        state.write_text(yaml.safe_dump(data))
        run("validate_cv_workspace", expected=1)
        run("validate_research_ledger")
        ledger = root / "workspace/research-ledger.yaml"
        ledger.write_text(yaml.safe_dump({"sources":[{"id":"s1","identity_confidence":"confirmed","source_class":"first_party","approval_status":"rejected"}],"claims":[{"id":"c1","type":"employment","status":"usable","evidence_strength":"direct","source_ids":["s1"]}]}))
        run("validate_research_ledger", expected=1)
        ledger.write_text("sources: []\nclaims: []\nconflicts: []\n")
        run("validate_job_fit")
        run("validate_cv_draft", "--allow-placeholders")
        run("validate_cv_draft", expected=1)
        # Verify the default OpenCode invocation respects persisted extended length.
        draft = root / "deliverables/cv-draft.md"
        draft.write_text("## Personligt brev\n" + "ord " * 150 + "\n## Professionell profil\n" + "ord " * 2600 + "\n## Nyckelkompetenser\n## Arbetslivserfarenhet\n## Utbildning och certifieringar\n")
        data["cv_length"] = {"requested": "extended", "resolved": "extended"}
        state.write_text(yaml.safe_dump(data))
        run("validate_cv_draft")
        run("validate_cv_draft", "--length-profile", "short", expected=1)
        run("validate_delivery_manifest", expected=1)
        (root / "deliverables/cv-final.md").write_text("# Synthetic CV\n")
        run("validate_delivery_manifest")
        run("package_cv_workspace")
        with zipfile.ZipFile(root / "deliverables/research-workspace.zip") as archive:
            manifest = yaml.safe_load(archive.read("manifest.yaml"))
            for entry in manifest["files"]:
                assert hashlib.sha256(archive.read(entry["path"])).hexdigest() == entry["sha256"]
            assert "deliverables/research-workspace.zip" not in archive.namelist()
        print("PASS: archive manifest and hashes")
if __name__ == "__main__":
    main()
