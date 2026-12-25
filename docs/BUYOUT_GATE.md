# BUYOUT_READY Gate

`BUYOUT_READY = false`

`ACQUISITION_CLOSED = false`

The exact acquisition snapshot is generated at
`docs/acquisition/gate-snapshot.json`. It must remain false until all required
primary evidence gates pass.

## Independent gate evidence

| Gate | Independent result |
|---|---|
| Portfolio registry | BLOCKED — 50 public repos and one public namespace are visible; six private repos are not accessible here |
| IP ownership | BLOCKED — proprietary license text exists, but no assignment/title matrix or signed title evidence |
| License transferability | BLOCKED — no signed transfer or repository-level assignment matrix |
| Reproducible build | PARTIAL — lockfile and pinned CI actions exist; no signed release |
| Production functionality | BLOCKED — local tests pass; independent live endpoint/provider/database verification is absent |
| Security controls | PARTIAL — pinned actions and tests exist; external scan/deployment evidence remains unverified |
| Financial statements | BLOCKED — repository evidence reports no payment, funds movement, receivable, or recognized revenue |
| Asset transfer | BLOCKED — procedures are staged, not executed or approved |
| Buyer engagement | BLOCKED — no authenticated buyer inquiry, NDA, LOI, or signed agreement |
| Signed agreement | BLOCKED — no signed purchase or asset-transfer agreement |

Run `python scripts/verify_acquisition_gates.py` for an evidence gate snapshot. A local test result, a lockfile, or a repository license does not set `BUYOUT_READY`.

## Required approval evidence

1. Owner approves the final diligence scope.
2. Legal counsel verifies formation, authority, IP ownership, assignments, and license transferability.
3. Every private repository is inventoried, pinned, licensed, and built.
4. Reproducible builds and signed releases exist for the exact transfer perimeter.
5. Security review completes for dependencies, secrets, branches, CI, deployments, and credentials.
6. Production functionality is independently observed from a defined environment.
7. Authenticated financial statements and settled-revenue evidence are attached.
8. Infrastructure and account transfer procedures are tested or signed off.
9. Actual buyer is identified and provides engagement evidence.
10. Signed purchase or asset-transfer agreement and closing conditions exist.
11. Qualified counsel authorizes the final closing.

## Explicitly prohibited at this stage

- inventing valuation;
- inventing buyer interest;
- inventing settlement or revenue;
- claiming legal title;
- stating regulatory endorsement;
- transferring ownership;
- moving funds;
- changing credentials or destinations;
- deploying to production.
