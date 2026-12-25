#!/usr/bin/env python3
import json
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
QUICKPROMPT = Path("/tmp/qp-ecosystem-audit/quickprompt-solutions")


def file_exists(relative):
    return (ROOT / relative).is_file()


def quickprompt_evidence():
    path = QUICKPROMPT / "ops/evidence/attached-audit-verification.json"
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def npm_test_passed():
    if not shutil.which("npm"):
        return False
    result = subprocess.run(
        ["npm", "test"],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    return result.returncode == 0


def main():
    financial = quickprompt_evidence()
    financial_effect = financial.get("financial_effect", {}) if financial else {}
    git_status = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    clean_release_candidate = git_status.stdout.strip() == ""

    gates = {
        "portfolio_registry": {
            "status": "BLOCKED",
            "evidence": "50 public repositories are source-visible; six private repositories and the 56th exact inventory remain unverified.",
        },
        "ip_ownership": {
            "status": "BLOCKED",
            "evidence": "License.md exists, but signed assignment, contractor, contributor, title, trademark, and patent evidence is not present.",
        },
        "license_transferability": {
            "status": "BLOCKED",
            "evidence": "A proprietary License.md exists, but no repository-level assignment matrix or signed license-transfer instrument is present.",
        },
        "reproducible_build": {
            "status": "PARTIAL",
            "evidence": "package-lock.json exists and the staged workflow pins checkout and setup-node SHAs; signed release evidence is absent.",
        },
        "production_functionality": {
            "status": "BLOCKED",
            "evidence": "Workspace tests pass locally, but live production deployment and independent endpoint/database verification are not established.",
        },
        "security_controls": {
            "status": "PARTIAL",
            "evidence": "Pinned CI actions, secret scan patterns, test suite, and least-privilege read permissions exist locally; external scans and live configuration remain unverified.",
        },
        "financial_statements": {
            "status": "BLOCKED",
            "evidence": json.dumps(financial_effect, sort_keys=True) if financial else "No recognized financial evidence file was found.",
        },
        "asset_transfer": {
            "status": "BLOCKED",
            "evidence": "Acquisition documents exist locally; infrastructure, credential, account, and repository transfer procedures are not executed or signed off.",
        },
        "buyer_engagement": {
            "status": "BLOCKED",
            "evidence": "No authenticated buyer inquiry, NDA, LOI, or signed agreement is present in the staged repository evidence.",
        },
        "signed_agreement": {
            "status": "BLOCKED",
            "evidence": "No signed purchase or asset-transfer agreement is present.",
        },
        "clean_release_candidate": {
            "status": "BLOCKED" if not clean_release_candidate else "PARTIAL",
            "evidence": "Staged changes are intentionally uncommitted" if not clean_release_candidate else "Candidate worktree is clean",
        },
        "local_tests": {
            "status": "PASS" if npm_test_passed() else "BLOCKED",
            "evidence": "npm test completed successfully" if npm_test_passed() else "npm test did not complete successfully",
        },
    }

    passed = all(gate["status"] in ("PASS", "PARTIAL") for gate in gates.values())
    buyout_ready = all(gate["status"] == "PASS" for gate in gates.values())
    report = {
        "BUYOUT_READY": buyout_ready,
        "acquisition_readiness": "PARTIAL",
        "supreme_head": subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        ).stdout.strip(),
        "gates": gates,
        "not_evidence": [
            "A passing local test",
            "A pinned action",
            "A lockfile",
            "A blockchain anchor",
            "A checkout link",
            "A Vercel or Koyeb status",
            "A repository license",
        ],
    }
    print(json.dumps(report, indent=2))
    return 0 if passed and not buyout_ready else 2


if __name__ == "__main__":
    sys.exit(main())
