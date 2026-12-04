**Contribution type** Builder → Intelligent Contracts

**Title** ChronoSpan — Leap-Second Interval Arithmetic

**Notes / Description**

ChronoSpan measures elapsed SI seconds between whole-second UTC labels and
advances or rewinds a timestamp by a signed duration. It represents the
inserted label `23:59:60Z` explicitly.

The leader and validators independently download the IERS and NIST leap-second
tables. They parse every transition, verify the publisher checksums, require
matching transition rows, and use the earlier expiry. Exact agreement on the
normalized table and both publishers' metadata is required. The contract
stores the agreed table by content digest. Callers select an immutable table
ID. Labels outside its coverage revert.

StudioNet verifies the import, a two-second interval across the 2016
insertion, forward and reverse navigation through `23:59:60Z`, and rejection
of a false leap label and dates outside coverage. `coverage()` reports the
half-open range `[first_utc, last_utc_exclusive)`: the inclusive last label
is accepted, the exclusive bound reverts - asserted by a pure test, a
direct-mode test and three live checks. The deterministic suite runs 53
tests without a VM; the direct-mode harness runs 11 more against mocked
publisher downloads, and 21 checks re-read the deployed instance.

**Evidence**

- Repository (GitHub): set the URL in
  [`deployments/chronospan.studionet.json`](deployments/chronospan.studionet.json)
  → `repository`, then prove local = record = published with
  `node samples/verify_source.mjs <raw-github-url>`
- Intelligent Contract: [`contracts/chrono_span.py`](contracts/chrono_span.py)
  (`sha256 e44ddcecb381f9ab511a788fb1aa818fd6642aabecc81082ecbc2fd9dc96735d`)
- Deployed contract:
  [0xA445532B43Ce8904a197B7e7Ca36bE79846BE956](https://explorer-studio.genlayer.com/address/0xA445532B43Ce8904a197B7e7Ca36bE79846BE956)
  — the source shown there must hash to the value above
- Deployment record:
  [`deployments/chronospan.studionet.json`](deployments/chronospan.studionet.json)
- Live verification: `node samples/verify_deployment.mjs` (21 checks,
  including the coverage boundary)
- Source provenance: `node samples/verify_source.mjs <raw-github-url>`
- Tests: `python -m pytest tests -q` (53 + 11)
- Documentation: [`docs/`](docs/) — architecture, API, consensus input,
  testing, deployment, samples and the line-by-line comparison with the
  reference contract

**Scope**

This repository is a pure Intelligent Contracts project. The submission is
this folder — `intelligent/` — whose contract is
[`contracts/chrono_span.py`](contracts/chrono_span.py). The UI workspace
([`../frontend/`](../frontend/README.md)) and the Vite build shell at the
repository root (`index.html`, `package.json`, `vite.config.ts`) are
excluded.
