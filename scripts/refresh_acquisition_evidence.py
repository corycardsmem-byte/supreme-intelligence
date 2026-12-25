#!/usr/bin/env python3
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OWNERS = ("cmiller9851-wq", "corycardsmem-byte")
TARGET_PUBLIC_REPOSITORIES = 50
REPORTED_PRIVATE_REPOSITORIES = 6
TARGET_TOTAL_REPOSITORIES = 56
OUTPUT_DIR = ROOT / "docs" / "acquisition"


def command(*args, cwd=ROOT):
    result = subprocess.run(
        args,
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "command failed")
    return result.stdout


def git_head():
    return command("git", "rev-parse", "HEAD").strip()


def public_inventory():
    repositories = []
    for owner in OWNERS:
        output = command(
            "gh",
            "repo",
            "list",
            owner,
            "--limit",
            "100",
            "--json",
            "nameWithOwner,defaultBranchRef,isPrivate,url",
        )
        for repo in json.loads(output):
            if repo["isPrivate"]:
                continue
            name = repo["nameWithOwner"]
            branch = (repo.get("defaultBranchRef") or {}).get("name") or "main"
            sha = command(
                "gh",
                "api",
                f"repos/{name}/commits/{branch}",
                "--jq",
                ".sha",
            ).strip()
            repositories.append(
                {
                    "repository": name,
                    "defaultBranch": branch,
                    "head": sha,
                    "url": repo["url"],
                    "visibility": "public",
                }
            )
    repositories.sort(key=lambda item: item["repository"].lower())
    return repositories


def cyclonedx_sbom():
    package_lock = json.loads((ROOT / "package-lock.json").read_text())
    components = []
    for path, metadata in sorted(package_lock.get("packages", {}).items()):
        if not path or not isinstance(metadata, dict):
            continue
        name = metadata.get("name")
        version = metadata.get("version")
        if not name or not version:
            parts = path.split("node_modules/")
            name = parts[-1] if len(parts) > 1 else path
            if not name or not version:
                continue
        components.append(
            {
                "type": "library",
                "name": name,
                "version": str(version),
                "purl": f"pkg:npm/{name}@{version}",
            }
        )
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.6",
        "version": 1,
        "metadata": {
            "component": {
                "type": "application",
                "name": "supreme-intelligence",
                "version": package_lock.get("version") or "1.0.0",
            }
        },
        "components": components,
    }


def write_exit_kit(public_repositories):
    supreme = next(
        (item for item in public_repositories if item["repository"] == "corycardsmem-byte/supreme-intelligence"),
        None,
    )
    supreme_head = supreme["head"] if supreme else git_head()
    content = f"""# Acquisition Exit Kit

**Supreme exact HEAD:** `{supreme_head}`

## Transfer perimeter

- Target repository total: {TARGET_TOTAL_REPOSITORIES}
- Public repositories visible here: {len(public_repositories)}
- Reported private repositories: {REPORTED_PRIVATE_REPOSITORIES}
- Private repositories verified exact: 0
- Current status: `PARTIAL`

## Required execution only after independent approval

1. Inventory all 56 repositories under authenticated owner credentials.
2. Pin every repository to a default-branch SHA and verify license/title status.
3. Export final dependency/SBOM evidence and security findings.
4. Execute transfer procedures in an approved staging environment.
5. Rotate credentials and secrets before and after transfer.
6. Verify DNS, domains, billing, Stripe, deployments, and repository ownership.
7. Obtain counsel, CPA, buyer, and signed-agreement evidence.
8. Close the transaction only with exact evidence for every required gate.

## Hard stops

- No credential or secret values are stored in this kit.
- No repository transfer or ownership change is performed by this script.
- No funds, Stripe payout, DNS, deployment, or account change is performed.
- `BUYOUT_READY` and `ACQUISITION_CLOSED` remain false until every gate passes.
"""
    (OUTPUT_DIR / "EXIT_KIT.md").write_text(content)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    public_repositories = public_inventory()
    pin_data = {
        "generatedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "supremeHead": git_head(),
        "targetTotalRepositories": TARGET_TOTAL_REPOSITORIES,
        "publicVerifiedRepositories": len(public_repositories),
        "publicTargetRepositories": TARGET_PUBLIC_REPOSITORIES,
        "reportedPrivateRepositories": REPORTED_PRIVATE_REPOSITORIES,
        "privateExactRepositoriesVerified": 0,
        "status": "PARTIAL",
        "repositories": public_repositories,
        "excluded": [
            "Six private cmiller9851-wq repositories are not visible to the current credential.",
        ],
    }
    (OUTPUT_DIR / "public-repository-pins.json").write_text(
        json.dumps(pin_data, indent=2) + "\n"
    )
    (OUTPUT_DIR / "supreme-cyclonedx-sbom.json").write_text(
        json.dumps(cyclonedx_sbom(), indent=2) + "\n"
    )
    write_exit_kit(public_repositories)

    gate_result = subprocess.run(
        ["python3", str(ROOT / "scripts" / "verify_acquisition_gates.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        gate_snapshot = json.loads(gate_result.stdout)
    except json.JSONDecodeError:
        print(gate_result.stdout, file=sys.stderr)
        return 2
    gate_snapshot["publicRepositoryPins"] = {
        "verified": len(public_repositories),
        "target": TARGET_PUBLIC_REPOSITORIES,
        "privateReported": REPORTED_PRIVATE_REPOSITORIES,
        "privateVerified": 0,
        "status": "PARTIAL",
    }
    (OUTPUT_DIR / "gate-snapshot.json").write_text(
        json.dumps(gate_snapshot, indent=2) + "\n"
    )
    print(
        json.dumps(
            {
                "supremeHead": git_head(),
                "publicRepositoriesPinned": len(public_repositories),
                "privateRepositoriesVerified": 0,
                "BUYOUT_READY": gate_snapshot["BUYOUT_READY"],
                "ACQUISITION_CLOSED": gate_snapshot["ACQUISITION_CLOSED"],
            },
            indent=2,
        )
    )
    return 0 if gate_snapshot["BUYOUT_READY"] else 2


if __name__ == "__main__":
    sys.exit(main())
