"""The daily run on several machines (track.py --shard / --merge) and publishing its results (engine/publish.py)."""
import json
import subprocess

import pandas as pd
import pytest

import track
from engine import config, ledger, publish
from helpers import strategy_code, synth_market, valid_meta, write_strategy

HALF = "r = prices.iloc[-1] / prices.iloc[0] - 1\nreturn {t: 0.5 * (r[t] > 0) for t in prices.columns}"


@pytest.fixture
def home(tmp_path, monkeypatch):
    """A small library with its own ledger, results and work folders; returns set_day(last session)."""
    for name, folder in (("STRATEGIES_DIR", "strategies"), ("LEDGER_DIR", "ledger"), ("RESULTS_DIR", "results"),
                         ("RUNS_CACHE_DIR", "runs"), ("LEDGER_PARTS_DIR", "parts")):
        monkeypatch.setattr(config, name, tmp_path / folder)
    write_strategy(config.STRATEGIES_DIR, config.BENCHMARK_ID, strategy_code(["SPY"], "return {'SPY': 1.0}"),
                   valid_meta(config.BENCHMARK_ID, ["SPY"], is_benchmark=True))
    for k in range(5):
        write_strategy(config.STRATEGIES_DIR, f"s{k}-x-2010", strategy_code(["A", "B"], HALF, lookback=20 + k),
                       valid_meta(f"s{k}-x-2010", ["A", "B"]))
    write_strategy(config.STRATEGIES_DIR, "bad-x-2010", strategy_code(["A"], "return {}", extra="import os\n"),
                   valid_meta("bad-x-2010", ["A"]))

    def set_day(end):
        market = synth_market(("SPY", "A", "B"), start="2016-06-01", end=end, seed=4)
        monkeypatch.setattr(track.data, "load_market", lambda *a, **k: market)
        monkeypatch.setattr(track.data, "load_factors", lambda: None)
    return set_day


def everything(folder):
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file()}


def results(folder):
    """The results files without the time they were written and the reuse counts."""
    out = {name: json.loads(raw) for name, raw in everything(folder).items()}
    for key in ("generated_at", "backtests"):
        out["index.json"].pop(key)
    return out


def test_several_machines_give_exactly_what_one_gives(home, tmp_path, monkeypatch):
    for day in ("2018-11-30", "2018-12-07"):
        home(day)
        for k in (1, 2, 3):
            assert track.shard(k, 3) == 0
            # each machine has its own folder of finished backtests
            for p in list(config.RUNS_CACHE_DIR.iterdir()):
                (tmp_path / f"all-{day}").mkdir(exist_ok=True)
                (tmp_path / f"all-{day}" / p.name).write_bytes(p.read_bytes())
        monkeypatch.setattr(config, "RUNS_CACHE_DIR", tmp_path / f"all-{day}")
        assert track.merge() == 0
        monkeypatch.setattr(config, "RUNS_CACHE_DIR", tmp_path / "runs")
    many = everything(config.LEDGER_DIR), results(config.RESULTS_DIR)
    assert len(many[1]["index.json"]["strategies"]) == 7

    for name in ("LEDGER_DIR", "RESULTS_DIR", "RUNS_CACHE_DIR"):
        monkeypatch.setattr(config, name, tmp_path / "one" / name)
    for day in ("2018-11-30", "2018-12-07"):
        home(day)
        assert track.main([]) == 0
    one = everything(config.LEDGER_DIR), results(config.RESULTS_DIR)
    assert one[0] == many[0] and one[1].keys() == many[1].keys()
    rows = {r["id"]: r for r in many[1]["index.json"]["strategies"]}
    for r in one[1]["index.json"]["strategies"]:
        assert rows[r["id"]] == r
    assert ledger.read_rows(config.LEDGER_DIR, "s1-x-2010").index[-1] == pd.Timestamp("2018-12-07")


def test_a_lost_machine_costs_its_strategies_one_run(home):
    home("2018-11-30")
    track.main([])
    before = everything(config.RESULTS_DIR)
    home("2018-12-07")
    track.shard(2, 3)                                       # its folder holds only its own backtests now
    assert track.merge() == 1                               # two machines never reported back
    assert everything(config.RESULTS_DIR) == before         # the published results stay
    grown = {s for s in ledger.read_registry(config.LEDGER_DIR) if len(ledger.read_rows(config.LEDGER_DIR, s))}
    assert grown == {"spy-buy-hold", "s0-x-2010", "s1-x-2010", "s3-x-2010"}    # ... and machine 2's records are in


def test_a_share_can_only_add_to_the_records(home, tmp_path):
    home("2018-11-30")
    track.main([])
    home("2018-12-07")
    track.main([])
    before = everything(config.LEDGER_DIR)
    part = tmp_path / "part"
    ledger.copy_part(["s1-x-2010"], part, config.LEDGER_DIR)
    assert ledger.absorb_part(part, config.LEDGER_DIR) == 0 and everything(config.LEDGER_DIR) == before
    path = ledger.csv_path(part, "s1-x-2010")
    path.write_bytes(path.read_bytes().replace(b"2018-12-04", b"2018-12-14", 1))
    with pytest.raises(ledger.LedgerError, match="recorded rows"):
        ledger.absorb_part(part, config.LEDGER_DIR)
    registry = ledger.read_registry(part)
    registry["s1-x-2010"]["versions"][0]["from"] = "2018-01-02"
    ledger.write_registry(registry, part)
    with pytest.raises(ledger.LedgerError, match="registry"):
        ledger.absorb_part(part, config.LEDGER_DIR)
    assert everything(config.LEDGER_DIR) == before


def sh(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def test_publishing_replaces_one_commit_and_nothing_new_means_no_run(tmp_path):
    root, vault, remote = tmp_path / "repo", tmp_path / "vault", tmp_path / "remote.git"
    for folder in (root, vault):
        folder.mkdir()
        sh("init", "-b", "main", cwd=folder)
        sh("config", "user.name", "t", cwd=folder)
        sh("config", "user.email", "t@example.com", cwd=folder)
    sh("init", "--bare", str(remote), cwd=tmp_path)
    for name in publish.CODE:
        path = root / name if "." in name else root / name / "x.txt"
        path.parent.mkdir(exist_ok=True)
        path.write_text("1")
    (root / ".gitignore").write_text("results/\nnode_modules/\n")
    (root / "site" / "node_modules").mkdir()
    (root / "site" / "node_modules" / "big.js").write_text("x")
    (vault / "data").mkdir()
    (vault / "data" / "a.txt").write_text("1")
    (vault / "OWNER.md").write_text("1")
    for folder in (root, vault):
        sh("add", "-A", cwd=folder)
        sh("commit", "-m", "1", cwd=folder)
    sh("remote", "add", "origin", str(remote), cwd=root)
    (root / "results").mkdir()
    (root / "results" / "index.json").write_text("{}")

    assert publish.published(root) == {}
    publish.push(vault, complete=True, root=root)
    assert sh("ls-tree", "-r", "--name-only", "live", cwd=remote).split() == [
        ".gitignore", "results/index.json", "results/state.json", "site/x.txt"]
    assert publish.published(root)["inputs"] == publish.inputs(vault, root)
    assert sh("status", "--porcelain", cwd=root) == ""                       # the checkout is untouched
    (root / "results" / "index.json").write_text("[]")
    publish.push(vault, complete=True, root=root)
    assert sh("rev-list", "--count", "live", cwd=remote) == "1"

    (vault / "OWNER.md").write_text("2")                                     # a note in the vault, not data
    sh("commit", "-am", "note", cwd=vault)
    assert publish.published(root)["inputs"] == publish.inputs(vault, root)
    (vault / "data" / "a.txt").write_text("2")                               # a new day of data
    sh("commit", "-am", "2", cwd=vault)
    assert publish.published(root)["inputs"] != publish.inputs(vault, root)
    done = publish.published(root)["complete"]
    state = publish.push(vault, complete=False, root=root)                   # some strategies missing: try again
    assert publish.published(root)["inputs"] != publish.inputs(vault, root) and state["complete"] == done
