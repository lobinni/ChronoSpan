#!/usr/bin/env node
/**
 * Prove that the source in three places is byte-identical:
 *
 *   1. the local file           intelligent/contracts/chrono_span.py
 *   2. the deployment record     deployments/chronospan.studionet.json -> source_sha256
 *   3. the published copy        a raw GitHub URL (optional argument)
 *
 * The deployed source shown by the explorer must hash to the same value;
 * compare it with the printed hash (or with the "Contract Source Code"
 * checksum on the address page).
 *
 *   node intelligent/samples/verify_source.mjs
 *   node intelligent/samples/verify_source.mjs https://raw.githubusercontent.com/ORG/REPO/main/intelligent/contracts/chrono_span.py
 */
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";

const LOCAL = new URL("../contracts/chrono_span.py", import.meta.url);
const RECORD = new URL(
  "../deployments/chronospan.studionet.json",
  import.meta.url
);

const sha256 = (buffer) =>
  createHash("sha256").update(buffer).digest("hex");

let failed = 0;
function check(label, actual, expected) {
  const ok = actual === expected;
  if (!ok) failed += 1;
  console.log(`${ok ? "PASS" : "FAIL"}  ${label}`);
  console.log(`      ${actual}`);
  if (!ok) console.log(`      expected ${expected}`);
}

const localHash = sha256(readFileSync(LOCAL));
const record = JSON.parse(readFileSync(RECORD, "utf8"));

console.log(`local     contracts/chrono_span.py\n          ${localHash}`);
console.log(`record    ${record.source}`);
console.log(`          ${record.source_sha256}`);
console.log(`deployed  ${record.explorer}\n`);

check("local file matches the deployment record", localHash, record.source_sha256);

const published = process.argv[2];
if (published) {
  const response = await fetch(published);
  if (!response.ok) {
    console.log(`FAIL  published source unreachable: HTTP ${response.status}`);
    failed += 1;
  } else {
    check(
      `published source matches (${new URL(published).host})`,
      sha256(Buffer.from(await response.arrayBuffer())),
      record.source_sha256
    );
  }
} else {
  console.log(
    "SKIP  pass a raw GitHub URL to also compare the published copy"
  );
}

console.log(
  failed === 0
    ? "\nSource matches. The explorer must show the same hash."
    : `\n${failed} mismatch(es) - do not trust this deployment.`
);
process.exit(failed === 0 ? 0 : 1);
