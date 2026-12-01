"""Every committed strategies/<id>/meta.json passes the schema, and the schema's invariants hold."""
import pytest

from engine import config
from engine.loader import discover, load_entry
from engine.validate import check_meta_schema
from helpers import valid_meta, write_strategy

ENTRIES = discover(config.STRATEGIES_DIR)


@pytest.mark.parametrize("entry", ENTRIES, ids=[e.id for e in ENTRIES])
def test_committed_meta_matches_schema(entry):
    chk = check_meta_schema(entry)
    assert chk["passed"], chk["detail"]


@pytest.mark.parametrize("change,word", [
    ({"status": "not_replicable", "instruments": ["SPY"]}, "instruments"),
    ({"status": "retired", "status_reason": None}, "status_reason"),
    ({"status": "failed", "status_reason": ""}, "status_reason"),
    ({"paper": None}, "paper"),                    # only benchmarks may have no paper
])
def test_schema_invariants(tmp_path, change, word):
    meta = valid_meta("inv-x-2020", ["SPY"]) | change
    chk = check_meta_schema(load_entry(write_strategy(tmp_path, "inv-x-2020", None, meta)))
    assert not chk["passed"] and word in chk["detail"]


def test_benchmark_may_have_no_paper(tmp_path):
    meta = valid_meta("bench-x-2020", ["SPY"], is_benchmark=True)
    assert check_meta_schema(load_entry(write_strategy(tmp_path, "bench-x-2020", None, meta)))["passed"]
