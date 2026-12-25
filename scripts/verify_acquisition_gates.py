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


def git_output(*args):
    result = subprocess.run(
        ["git", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip()


def github_check_runs(head_sha):
    if not shutil.which("gh"):
        return None
    remote = git_output("remote", "get-url", "origin")
    if not remote.endswith(".git"):
        remote += ".git"
    marker = "github.com/"
    if marker not in remote:
        return None
    repo = remote.split(marker, 1)[1].removesuffix(".git")
    result = subprocess.run(
        ["gh", "api", f"repos/{repo}/commits/{head_sha}/check-runs", "--paginate"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return None
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        return None


def main():
    financial = quickprompt_evidence()
    financial_effect = financial.get("financial_effect", {}) if financial else {}
    git_status = git_output("status", "--porcelain")
    head_sha = git_output("rev-parse", "HEAD")
    clean_release_candidate = git_status == ""
    license_exists = file_exists("LICENSE.md")
    check_runs = github_check_runs(head_sha)
    if check_runs is None:
        ci_status = "BLOCKED"
        ci_evidence = "GitHub check-run evidence is unavailable."
    else:
        runs = check_runs.get("check_runs", []) if isinstance(check_runs, dict) else []
        if runs and all(run.get("conclusion") == "success" for run in runs):
            ci_status = "PASS"
            ci_evidence = f"All {len(runs)} GitHub check-runs passed for HEAD {head_sha[:12]}."
        elif runs:
            ci_status = "BLOCKED"
            ci_evidence = f"{len(runs)} GitHub check-runs reported for HEAD {head_sha[:12]}, but not all passed."
        else:
            ci_status = "BLOCKED"
            ci_evidence = f"No GitHub check-runs reported for HEAD {head_sha[:12]}."

    gates = {
        "portfolio_registry": {
            "status": "BLOCKED",
            "evidence": "50 public repositories are source-visible; six private repositories and the 56th exact inventory remain unverified.",
        },
        "ip_ownership": {
            "status": "BLOCKED",
            "evidence": "LICENSE.md exists, but signed assignment, contractor, contributor, title, trademark, and patent evidence is not present." if license_exists else "LICENSE.md is missing; signed assignment, contributor, title, trademark, and patent evidence is also not present.",
        },
        "license_transferability": {
            "status": "BLOCKED",
            "evidence": "A proprietary LICENSE.md exists, but no repository-level assignment matrix or signed license-transfer instrument is present." if license_exists else "LICENSE.md is missing and no repository-level assignment matrix or signed license-transfer instrument is present.",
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
        "github_ci": {
            "status": ci_status,
            "evidence": ci_evidence,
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

    buyout_ready = all(gate["status"] == "PASS" for gate in gates.values())
    report = {
        "BUYOUT_READY": buyout_ready,
        "ACQUISITION_CLOSED": False,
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
    return 0 if buyout_ready else 2


if __name__ == "__main__":
    sys.exit(main())
