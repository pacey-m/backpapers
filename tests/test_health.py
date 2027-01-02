"""The daily watchdog (engine/health.py): quiet while everything runs, one line for each thing that stopped."""
import json
from datetime import datetime, timedelta, timezone

import pytest

from engine import health

NOW = datetime(2026, 12, 26, 16, 0, tzinfo=timezone.utc)


def ago(**kw) -> str:
    return f"{NOW - timedelta(**kw):%Y-%m-%dT%H:%M:%SZ}"


@pytest.fixture
def world(tmp_path):
    """A repo, a vault and GitHub answers in which everything is fine; ``check()`` runs the watchdog on them."""
    root, vault = tmp_path / "repo", tmp_path / "vault"
    (root / "pipeline" / "queue").mkdir(parents=True)
    (root / "docs").mkdir()
    (vault / "data" / "futures").mkdir(parents=True)

    class World:
        updated, accounts, bought, published = ago(hours=9)[:16] + "Z", ago(hours=9)[:16] + "Z", ago(hours=20), ago(hours=5)
        runs = {"pipeline.yml": (ago(hours=8), ago(hours=5)), "texts.yml": (ago(hours=8), ago(hours=5)), "daily.yml": (ago(hours=3), ago(hours=2, minutes=50))}
        build = "success"
        papers = [{"date": "2026-12-26", "outcome": "published", "stage": "done"}] * 30

        def check(self) -> list[str]:
            (vault / "data" / "status.json").write_text(json.dumps({"updated": self.updated, "accounts": self.accounts}))
            (vault / "data" / "futures" / "purchases.csv").write_text(f"time,schema\n{ago(days=9)},a\n{self.bought},b\n")
            (root / "pipeline" / "queue" / "runs.jsonl").write_text("\n".join(json.dumps(p) for p in self.papers))

            def api(path):
                if path.startswith("commits/live"):
                    return {"check_runs": [{"name": "Workers Builds", "conclusion": self.build}]}
                start, end = self.runs[path.split("/")[2]]
                return {"workflow_runs": [{"run_started_at": start, "updated_at": end}] if end else []}

            return health.problems(vault, NOW, root, api, lambda r: {"published": self.published})

    World.root = root
    return World()


def test_quiet_while_everything_runs(world):
    assert world.check() == []


@pytest.mark.parametrize("change, says", [
    ({"updated": "2026-12-23T07:02Z"}, "prices collected"),
    ({"accounts": "2026-12-22T07:02Z"}, "company accounts collected"),
    ({"accounts": None}, "company accounts collected (backpapers-data, workflow collect): never"),
    ({"bought": ago(days=5)}, "futures prices bought"),
    ({"published": ago(days=3)}, "results published"),
    ({"published": None}, "never"),
    ({"runs": {"pipeline.yml": (ago(days=4), ago(days=4)), "texts.yml": (ago(hours=8), ago(hours=5)), "daily.yml": (ago(hours=1), ago(hours=1))}}, "run of pipeline.yml"),
    ({"runs": {"pipeline.yml": (ago(hours=9), ago(hours=8)), "texts.yml": (ago(hours=8), ago(hours=5)), "daily.yml": (None, None)}}, "run of daily.yml: never"),
    ({"runs": {"pipeline.yml": (ago(hours=9), ago(hours=8)), "texts.yml": (ago(hours=8), ago(hours=5)), "daily.yml": (ago(hours=9), ago(hours=5))}}, "took 240 minutes"),
    ({"build": "failure"}, "website was not built"),
])
def test_each_thing_that_stops_is_named(world, change, says):
    for name, value in change.items():
        setattr(world, name, value)
    found = world.check()
    assert len(found) == 1 and says in found[0]


def test_papers_that_crash_or_mostly_fail(world):
    crash = {"date": "2026-12-25", "outcome": "error", "stage": "crash", "reason": "InvalidURL: a space"}
    limit = {"date": "2026-12-25", "outcome": "error", "stage": "llm", "reason": "You've hit your limit"}
    world.papers = world.papers + [limit] * 9 + [crash] * 2
    assert world.check() == []                                   # one paper's bad luck, and the usage limit
    world.papers = world.papers + [crash]
    assert world.check() == ["the pipeline crashed on 3 papers in 2 days: InvalidURL"]
    world.papers = [dict(crash, date="2026-12-01")] * 9 + [{"date": "2026-12-26", "outcome": "failed", "stage": "gate"}] * 20
    assert world.check() == ["20 of the last 20 papers failed"]


def test_a_note_for_the_owner_is_an_alarm_until_it_is_removed(world):
    (world.root / health.NOTE).write_text("Raise the spending limit?")
    assert len(world.check()) == 1
