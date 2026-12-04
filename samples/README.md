# Samples

Everything in `samples/` is runnable code a coder can copy. None of it is
part of the contract submission.

| Sample | Needs | What it shows |
| --- | --- | --- |
| `samples/local_demo.py` | plain Python 3 | the whole contract core: parse both publisher files, digest, measure across the 2016 insertion, walk forward and backward through `23:59:60Z`, show the reverts |
| `samples/build_publisher_files.py` | plain Python 3 | regenerate `publisher_files/` from `tests/fixtures/schedule.json` |
| `samples/publisher_files/` | none | byte-exact IERS and NIST files with valid checksums, plus a manifest |
| `samples/deploy_and_call.py` | `genlayer-py` | deploying `ChronoSpan` and calling `import_schedule`, `measure`, `advance`, `rewind` over RPC |
| `samples/query.mjs` | `genlayer-js` | read-only calls against a deployed address: `list_tables`, `coverage`, `measure`, `next_transition` |
| `samples/verify_deployment.mjs` | `genlayer-js` | 13 asserted checks against `0xA445532B43Ce8904a197B7e7Ca36bE79846BE956`, exits non-zero on the first failure |

Live instance: [`0xA445532B43Ce8904a197B7e7Ca36bE79846BE956`](https://explorer-studio.genlayer.com/address/0xA445532B43Ce8904a197B7e7Ca36bE79846BE956)
(Studionet) — both `.mjs` samples default to it.

Full instructions: [docs/SAMPLES.md](../docs/SAMPLES.md).
