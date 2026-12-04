"""Repository hygiene: the deployment record must stay in step with the
contract source, the documentation and the samples.

These six tests are the guard against stale information. They fail when the
contract is edited without updating the record, when a document mentions an
address that is not the recorded one, or when the documented expectations
stop matching the fixture the tests use. Run them in tier 1, alongside the
rest of the deterministic suite.
"""

import ast
import hashlib
import json
import re
from pathlib import Path

import pytest

INTELLIGENT = Path(__file__).resolve().parents[1]
ROOT = INTELLIGENT.parent
RECORD_PATH = INTELLIGENT / "deployments" / "chronospan.studionet.json"

ADDRESS_RE = re.compile(r"0x[0-9a-fA-F]{40}")
SKIP_DIRS = {"node_modules", "dist", ".git", "__pycache__", ".pytest_cache"}
TEXT_SUFFIXES = {".md", ".py", ".json", ".mjs", ".ts", ".tsx", ".html", ".yaml", ".yml", ".toml", ".txt"}


@pytest.fixture(scope="session")
def record() -> dict:
    return json.loads(RECORD_PATH.read_text(encoding="utf-8"))


def scanned_files():
    """Every text file of the submission, plus the UI workspace when the
    repository root is present (the folder is standalone after submission)."""
    bases = [INTELLIGENT]
    if (ROOT / "frontend").is_dir():
        bases.append(ROOT)
    seen = set()
    for base in bases:
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path in seen:
                continue
            if any(part in SKIP_DIRS for part in path.parts):
                continue
            if path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            seen.add(path)
            yield path


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def test_record_addresses_are_well_formed(record):
    address = record["address"]
    assert re.fullmatch(r"0x[0-9a-fA-F]{40}", address)
    assert record["explorer"].endswith(address)
    assert record["network"] == "studionet"
    assert record["schema"] == "chronospan/v1"


def test_only_the_recorded_address_is_mentioned(record):
    """No document may keep an address from an older deployment."""
    expected = record["address"]
    found: set = set()
    for path in scanned_files():
        found.update(ADDRESS_RE.findall(read(path)))
    stale = sorted(found - {expected})
    assert not stale, f"stale or unexpected addresses in the repository: {stale}"


def test_docs_point_at_the_deployed_instance(record):
    address = record["address"]
    required = [
        INTELLIGENT / "README.md",
        INTELLIGENT / "SUBMISSION.md",
        INTELLIGENT / "docs" / "DEPLOYMENT.md",
        INTELLIGENT / "samples" / "query.mjs",
        INTELLIGENT / "deployments" / "README.md",
        ROOT / "README.md",
    ]
    missing = [
        str(path.relative_to(ROOT))
        for path in required
        if path.is_file() and address not in read(path)
    ]
    assert not missing, f"documents missing the deployed address: {missing}"


def test_source_hash_matches_the_contract_file(record):
    source = INTELLIGENT / record["source"]
    assert source.is_file()
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    assert digest == record["source_sha256"]


def test_record_lists_every_public_method(record):
    tree = ast.parse((INTELLIGENT / record["source"]).read_text(encoding="utf-8"))
    contract = next(node for node in tree.body if isinstance(node, ast.ClassDef))
    methods = [
        node.name
        for node in contract.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and any(
            isinstance(decorator, ast.Attribute)
            and decorator.attr in {"write", "view"}
            for decorator in node.decorator_list
        )
    ]
    assert sorted(methods) == sorted(record["public_methods"])


def test_record_expectations_match_the_fixture(record, core, schedule):
    """Everything the record promises about an imported table must be what
    the deterministic suite actually computes."""
    expected = record["expected_after_import"]
    bounds = core["coverage_bounds"](schedule["rows"], schedule["expires_ntp"])

    assert expected["coverage_first_utc"] == bounds["first_utc"]
    assert expected["coverage_last_utc_inclusive"] == bounds["last_utc"]
    assert expected["coverage_last_utc_exclusive"] == bounds["last_utc_exclusive"]
    assert expected["transition_count"] == len(schedule["rows"])
    assert expected["fixture_table_id"] == core["content_digest"](
        core["canonical"](schedule)
    )
