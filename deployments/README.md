# Deployments

**Last updated:** 2026-12-04.

One JSON record per deployed instance. Nothing else in the repository
depends on this folder, and nothing in this folder is part of a contract
submission — a submission is `contracts/` alone.

Only the current instance is recorded. When a contract is redeployed, update
`address`, `explorer`, `source_sha256` and `recorded_on` in place and remove
every mention of the previous address: `tests/test_repository.py` fails the
suite if any other `0x…` address survives anywhere in the repository.

## Records

| File | Network | Address |
| --- | --- | --- |
| [`chronospan.studionet.json`](chronospan.studionet.json) | Studionet | [`0xA445532B43Ce8904a197B7e7Ca36bE79846BE956`](https://explorer-studio.genlayer.com/address/0xA445532B43Ce8904a197B7e7Ca36bE79846BE956) |

## Record shape

| Field | Meaning |
| --- | --- |
| `address` | deployed contract address, checksummed as published by the explorer |
| `explorer` | canonical read-only link for that address |
| `network` | the GenLayer network the address lives on |
| `source` | path of the source file that was submitted |
| `source_sha256` | sha256 of that source at deploy time — compare with the explorer's source before trusting a call |
| `repository` | GitHub URL of this repository; set it before submitting so the published source can be diffed against `source_sha256` |
| `deployment_tx`, `deployer`, `recorded_on` | filled in from the deploy receipt; `null` until then |
| `expected_after_import` | what the instance must answer once `import_schedule()` has run |

## Keeping a record honest

```sh
sha256sum contracts/chrono_span.py        # must equal source_sha256
python -m pytest tests -q                 # must stay green
node samples/verify_deployment.mjs        # must exit 0 (21 checks)
node samples/verify_source.mjs <raw-github-url>   # local = record = published
```

`verify_deployment.mjs` talks to the address in the record and asserts the
behaviour listed in `expected_after_import`, so a redeploy that silently
changes the contract fails the check instead of quietly disagreeing with the
documentation.

When you redeploy: copy this file, update `address`, `explorer`,
`source_sha256` and `deployment_tx`, move the old file to
`archive/`, and re-run the verification script against the new address.
