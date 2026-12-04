# Deployment and live verification

> Commands run from the `intelligent/` folder. The `frontend/` workspace and
> the Vite shell at the repository root are unrelated to this process.

ChronoSpan is deployed on Studionet:

```
0xA445532B43Ce8904a197B7e7Ca36bE79846BE956
https://explorer-studio.genlayer.com/address/0xA445532B43Ce8904a197B7e7Ca36bE79846BE956
```

The machine-readable record lives in
[`deployments/chronospan.studionet.json`](../deployments/chronospan.studionet.json).

## 1. Deploy

```sh
genvm-lint check contracts/chrono_span.py     # static analysis
python -m pytest tests -q                     # 53 deterministic + 11 harness tests

# through GenLayer Studio (studio.genlayer.com): paste contracts/chrono_span.py
# or through the CLI, which deploys the file as-is:
gltest --network studionet deploy contracts/chrono_span.py
```

The constructor takes no arguments and the contract starts with empty
storage: there is nothing to configure, because a table only exists after
the network has agreed on publisher evidence.

## 2. Record it

Write the address, network, source path and `sha256sum contracts/chrono_span.py`
into `deployments/<contract>.<network>.json`, and set `repository` to the
GitHub URL of this repository. See
[`deployments/README.md`](../deployments/README.md) for the field meanings.

## 3. Match the three copies of the source

A reviewer must be able to hash three places and get one value:

```sh
sha256sum contracts/chrono_span.py
# e44ddcecb381f9ab511a788fb1aa818fd6642aabecc81082ecbc2fd9dc96735d

node samples/verify_source.mjs https://raw.githubusercontent.com/ORG/REPO/main/intelligent/contracts/chrono_span.py
```

| Copy | Where it is checked |
| --- | --- |
| local file | `sha256sum` / `verify_source.mjs` |
| deployment record | `source_sha256` in `deployments/chronospan.studionet.json` |
| published GitHub source | raw URL passed to `verify_source.mjs` |
| deployed source | the source panel on the explorer address page - it must print the same hash |

`verify_source.mjs` exits non-zero if any copy differs. The current expected
hash is:

```
e44ddcecb381f9ab511a788fb1aa818fd6642aabecc81082ecbc2fd9dc96735d
```

## 4. First write: import the schedule

`import_schedule()` is the only write method. It takes no arguments and no
caller evidence — the leader and every validator download both publisher
lists, verify them and must return byte-identical canonical JSON.

```sh
node samples/query.mjs 0xA445532B43Ce8904a197B7e7Ca36bE79846BE956   # reads
# write, from a wallet or a funded account:
#   client.writeContract({ address, functionName: "import_schedule", args: [] })
```

Consensus writes on Studionet take roughly a minute while validators
re-download the evidence. The receipt returns the table id: 64 hex
characters, the sha256 of the agreed record.

## 5. Verify the live instance

```sh
npm install genlayer-js
node samples/verify_deployment.mjs                    # uses the record's address
node samples/verify_deployment.mjs 0xYourOtherAddress # or any other instance
```

The script exits non-zero on the first failure. Twenty-one checks:

| # | Check | Expected |
| --- | --- | --- |
| 1-2 | `list_tables()` | at least one agreed table, each a 64-hex digest |
| 3-5 | `table_meta(id)` | schema `chronospan/v1`, 28 transitions, both publisher hosts |
| 6-7 | `coverage(id)` | `first_utc` `1972-01-01T00:00:00Z`, `first < last < exclusive` |
| 8-10 | `measure(id, 2016-12-31T23:59:59Z, 2017-01-01T00:00:00Z)` | `elapsed_seconds` **2**, `offset_changes` `[[3692217600, 37]]`, table id echoed |
| 11-12 | `advance` / `rewind` | `2016-12-31T23:59:60Z` and back to `2016-12-31T23:59:59Z` |
| 13-14 | `next_transition(id, 2016-06-01T00:00:00Z)` | inserted `2016-12-31T23:59:60Z`, effective `2017-01-01T00:00:00Z` |
| **15** | **boundary:** `measure(first_utc, last_utc)` | succeeds — the inclusive last label is accepted |
| **16** | **boundary:** `measure(first_utc, last_utc_exclusive)` | reverts `outside schedule coverage` |
| **17** | **boundary:** `advance(last_utc, 1)` | reverts `outside schedule coverage` |
| 18 | `get_table("0" × 64)` | reverts `unknown table id` |
| 19 | `measure(id, 1971-…, …)` | reverts `outside schedule coverage` |
| 20 | `advance(id, 2016-12-30T23:59:60Z, 1)` | reverts `does not exist` |
| 21 | `measure(id, end, start)` | reverts `end label precedes start label` |

Checks 15-17 prove that the range `coverage()` reports agrees with what the
contract actually accepts and rejects: `last_utc` is the final accepted
label, `last_utc_exclusive` is the first rejected one, and they are one SI
second apart.

Checks 18-21 prove the revert paths are live on chain and not only in the
unit suite.

## 6. What is *not* verified by a read

`measure` and friends only prove arithmetic against the table the instance
already holds. Whether that table came from honest publisher evidence is
established at import time, by consensus — which is why the verification
script checks `sources` (two publishers, both URLs) as well as the rows.

Re-running `import_schedule()` on a fresh instance is the only way to see the
consensus path execute; on an existing instance it is idempotent and returns
the same id.
