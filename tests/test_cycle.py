"""The scheduled pipeline run (pipeline/cycle.py): batches, backlog, usage limit, lock, git handling."""
from __future__ import annotations

import subprocess

import pytest

from pipeline import cycle, settings
from pipeline.store import Paths, append_jsonl


class FakeGit:
    """Records git calls; ``fail`` = {subcommand: how many times it fails first}."""

    def __init__(self, fail: dict[str, int] | None = None, ahead: str = "1", new: str = ""):
        self.calls: list[tuple[str, ...]] = []
        self.fail = dict(fail or {})
        self.ahead = ahead
        self.new = new                      # `git diff --name-only @{u}..HEAD -- strategies`

    def __call__(self, root, *args):
        self.calls.append(args)
        code = 0
        if self.fail.get(args[0], 0) > 0:
            self.fail[args[0]] -= 1
            code = 1
        out = {"rev-list": self.ahead, "diff": self.new}.get(args[0], "")
        return subprocess.CompletedProcess(["git", *args], code, out, "boom" if code else "")

    def count(self, sub: str) -> int:
        return sum(1 for a in self.calls if a[0] == sub)


class FakeBatch:
    """A queue of ``new`` new and ``old`` backlog papers; Claude refuses after ``stop_after`` papers."""

    def __init__(self, new=0, old=0, stop_after=None, clock=None, reason="Claude AI usage limit reached"):
        self.new, self.old, self.stop_after, self.reason = new, old, stop_after, reason
        self.calls: list[tuple[int, bool]] = []
        self.budgets: list[float | None] = []
        self.sent = 0
        self.clock = clock                  # a FakeClock: each batch takes an hour

    def __call__(self, paths, limit, commit, backlog, max_minutes, log, model):
        assert commit
        self.calls.append((limit, backlog))
        self.budgets.append(max_minutes)
        if self.clock:
            self.clock.t += 3600
        recs = []
        while len(recs) < limit:
            pool = "new" if self.new else ("old" if backlog and self.old else None)
            if pool is None:
                break
            if self.stop_after is not None and self.sent >= self.stop_after:
                recs.append({"outcome": "error", "stage": "llm", "reason": self.reason})
                break
            setattr(self, pool, getattr(self, pool) - 1)
            self.sent += 1
            recs.append({"outcome": "rejected"})
        return recs


@pytest.fixture
def paths(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "DAILY_LIMIT", 3)
    p = Paths.under(tmp_path)
    p.queue.mkdir(parents=True)
    return p


def run(paths, batch, git=None, **kw):
    found = []
    kw.setdefault("track", lambda log: None)
    kw.setdefault("chain", lambda log: None)
    code = cycle.run(paths, batch=batch, run_git=git or FakeGit(), find=lambda p: found.append(1),
                     log=lambda m: None, **kw)
    return code, found


def test_cycle_takes_every_new_paper_in_batches_and_pushes_each(paths):
    batch, git = FakeBatch(new=7, old=50), FakeGit()
    code, found = run(paths, batch, git)
    assert code == 0 and found == [1]
    assert batch.calls == [(3, False), (3, False), (3, False)]     # 3 + 3 + 1: the queue ran dry
    assert batch.old == 50                                         # the backlog is untouched by default
    assert git.calls[0][0] == "status" and git.calls[1][:2] == ("pull", "--rebase")   # tidy, then update
    assert git.count("push") == 4                                  # after each batch, and once at the end


def test_cycle_starts_the_daily_run_once_after_pushing_new_strategies(paths, monkeypatch):
    monkeypatch.setattr(cycle.time, "sleep", lambda s: None)
    started = []
    new = "strategies/x-2026/meta.json"
    run(paths, FakeBatch(new=4), FakeGit(new=new), track=started.append)
    assert len(started) == 1                                       # at the end, not after every batch
    started.clear()
    run(paths, FakeBatch(new=4), FakeGit(new=""), track=started.append)
    assert started == []                                           # nothing published: no extra run
    run(paths, FakeBatch(new=4), FakeGit(new=new, fail={"push": 99}), track=started.append)
    assert started == []                                           # not on GitHub yet: nothing to register


def test_a_long_cycle_also_starts_the_daily_run_on_the_way(paths):
    clock, started = FakeClock(), []                               # every batch takes an hour
    run(paths, FakeBatch(new=12, clock=clock), FakeGit(new="strategies/x-2026/meta.json"), clock=clock,
        track=lambda log: started.append(clock.t / 3600))
    assert len(started) == 3 and started[0] == 2                   # after 2 h (over 90 minutes), 4 h, and the end


def test_start_tracking_runs_only_on_github_actions(monkeypatch):
    calls, logs = [], []

    def fake(cmd, **kw):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    cycle.start_tracking(logs.append, fake)
    assert calls == []                                             # on a computer: nothing
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("GH_TOKEN", "t")
    monkeypatch.setenv("GITHUB_REPOSITORY", "owner/backpapers")
    monkeypatch.setattr(cycle.shutil, "which", lambda name: "/usr/bin/gh")
    cycle.start_tracking(logs.append, fake)
    assert calls == [["gh", "workflow", "run", "daily.yml", "--repo", "owner/backpapers"]]


def test_cycle_does_the_backlog_after_the_new_papers(paths):
    batch = FakeBatch(new=2, old=10)
    run(paths, batch, backlog=5)
    assert batch.calls == [(3, False), (3, True), (2, True)]
    assert batch.new == 0 and batch.old == 5


def test_cycle_stops_at_the_usage_limit(paths):
    batch = FakeBatch(new=10, old=10, stop_after=4)
    code, _ = run(paths, batch, backlog=5)
    assert code == 0 and batch.calls == [(3, False), (3, False)]   # no backlog after Claude refused


def test_cycle_fails_loudly_when_the_login_no_longer_works(paths):
    # The usage limit right at the start is normal: the next run carries on.
    code, _ = run(paths, FakeBatch(new=5, stop_after=0))
    assert code == 0
    # Every call refused for another reason (an expired token): the run fails, so GitHub emails the owner.
    code, _ = run(paths, FakeBatch(new=5, stop_after=0, reason="OAuth token has expired. Please run /login"))
    assert code == 1
    # Some papers got through before a refusal: not a login problem.
    code, _ = run(paths, FakeBatch(new=5, stop_after=2, reason="API Error: 500"))
    assert code == 0


class FakeClock:
    def __init__(self):
        self.t = 0.0

    def __call__(self) -> float:
        return self.t


def test_cycle_starts_no_paper_once_its_time_budget_is_used(paths):
    clock = FakeClock()
    batch = FakeBatch(new=10, old=50, clock=clock)
    code, _ = run(paths, batch, backlog=50, max_minutes=150, clock=clock)
    assert code == 0 and batch.calls == [(3, False)] * 3       # 9 of 10 new papers, then no time left
    assert batch.budgets == [150, 90, 30] and batch.old == 50  # each batch gets what is left
    no_budget = FakeBatch(new=2)
    run(paths, no_budget)
    assert no_budget.budgets == [None]


def test_a_full_run_starts_the_next_one_while_papers_wait(paths):
    chained = []
    clock = FakeClock()
    run(paths, FakeBatch(new=10, old=50, clock=clock), backlog=50, max_minutes=150, clock=clock,
        chain=chained.append)
    assert len(chained) == 1                                      # time ran out with papers waiting
    chained.clear()
    run(paths, FakeBatch(new=2, old=1), backlog=50, max_minutes=150, clock=FakeClock(), chain=chained.append)
    assert chained == []                                          # queue ran dry in time: no next run
    run(paths, FakeBatch(new=2, old=50), backlog=5, max_minutes=150, clock=FakeClock(), chain=chained.append)
    assert len(chained) == 1                                      # backlog quota done early, more waiting
    chained.clear()
    clock = FakeClock()
    run(paths, FakeBatch(new=10, old=50, stop_after=4, clock=clock), backlog=50, max_minutes=150, clock=clock,
        chain=chained.append)
    assert chained == []                                          # usage limit: wait for the schedule


def test_start_next_run_dispatches_the_pipeline_only_when_switched_on(monkeypatch):
    calls, logs = [], []

    def fake(cmd, **kw):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("GH_TOKEN", "t")
    monkeypatch.setenv("GITHUB_REPOSITORY", "owner/backpapers")
    monkeypatch.setattr(cycle.shutil, "which", lambda name: "/usr/bin/gh")
    monkeypatch.delenv("CHAIN_RUNS", raising=False)
    cycle.start_next_run(logs.append, fake)
    assert calls == []                                            # off unless the owner switches it on
    monkeypatch.setenv("CHAIN_RUNS", "Yes")
    cycle.start_next_run(logs.append, fake)
    assert calls == [["gh", "workflow", "run", "pipeline.yml", "--repo", "owner/backpapers"]]


def test_chaining_with_an_end_date_switches_itself_off(monkeypatch):
    from datetime import datetime, timezone
    utc = lambda *a: datetime(*a, tzinfo=timezone.utc)
    monkeypatch.setenv("CHAIN_RUNS", "2026-12-23")
    assert cycle.chaining_on(utc(2026, 12, 21)) and cycle.chaining_on(utc(2026, 12, 23, 23, 59))
    assert not cycle.chaining_on(utc(2026, 12, 24))
    monkeypatch.setenv("CHAIN_RUNS", "2026-12-23T20:00-08:00")          # 8pm Pacific = 04:00 UTC
    assert cycle.chaining_on(utc(2026, 12, 24, 3, 59))
    assert not cycle.chaining_on(utc(2026, 12, 24, 4, 0))
    monkeypatch.setenv("CHAIN_RUNS", "2026-12-24T04:00Z")
    assert cycle.chaining_on(utc(2026, 12, 24, 3, 59)) and not cycle.chaining_on(utc(2026, 12, 24, 4))
    monkeypatch.setenv("CHAIN_RUNS", "no")
    assert not cycle.chaining_on(utc(2026, 12, 21))


def test_the_end_of_the_usage_limit_is_read_from_claudes_message():
    from datetime import datetime, timezone
    utc = lambda *a: datetime(*a, tzinfo=timezone.utc)
    at = lambda text, now=utc(2026, 12, 31, 22, 26): cycle.reset_time(f"You've hit your limit · resets {text}", now)
    assert at("1:20am (UTC)") == utc(2027, 1, 1, 1, 20) and at("11pm (UTC)") == utc(2026, 12, 31, 23)
    assert at("Jan 5, 4am (UTC)") == utc(2027, 1, 5, 4) and at("12am (UTC)") == utc(2027, 1, 1)
    assert at("3pm (America/Los_Angeles)") == utc(2026, 12, 31, 23)
    assert at("soon") is None and at("3pm (Nowhere/Else)") is None and at("Feb 31, 4am (UTC)") is None


def test_a_run_stopped_at_the_limit_notes_when_the_next_one_may_start(paths, monkeypatch):
    note, reason = paths.queue / "resume_at.txt", "You've hit your 5-hour limit · resets 6:20am (UTC)"
    monkeypatch.setenv("CHAIN_RUNS", "no")                  # the owner's switch
    run(paths, FakeBatch(new=5, stop_after=2, reason=reason))
    assert not note.exists()
    monkeypatch.setenv("CHAIN_RUNS", "yes")
    run(paths, FakeBatch(new=5, stop_after=2, reason="OAuth token has expired"))
    assert not note.exists()
    run(paths, FakeBatch(new=5, stop_after=2, reason=reason))
    assert note.read_text().strip().endswith("T06:20Z")


def test_one_run_is_started_for_each_limit_that_is_over(tmp_path):
    from datetime import datetime, timezone
    from pipeline import resume
    note, hour = tmp_path / "resume_at.txt", lambda h, m=0: datetime(2027, 1, 2, h, m, tzinfo=timezone.utc)
    last = lambda t: lambda path: {"workflow_runs": [{"created_at": t}]}
    assert not resume.due(note, hour(7), last("2027-01-02T04:00:00Z"))         # no limit was hit
    note.write_text("2027-01-02T06:20Z\n")
    assert not resume.due(note, hour(6, 19), last("2027-01-02T04:00:00Z"))
    assert resume.due(note, hour(6, 41), last("2027-01-02T04:00:00Z"))
    assert not resume.due(note, hour(7, 11), last("2027-01-02T06:41:30Z"))     # that run has begun


def test_cycle_stops_when_it_cannot_pull(paths):
    batch, git = FakeBatch(new=5), FakeGit(fail={"pull": 1})
    code, found = run(paths, batch, git)
    assert code == 1 and batch.calls == [] and found == []
    assert ("rebase", "--abort") in git.calls


def test_only_one_cycle_runs_at_a_time(paths):
    batch = FakeBatch(new=5)
    with cycle.lock(paths.root / "logs" / "cycle.lock"):
        with pytest.raises(cycle.Busy):
            with cycle.lock(paths.root / "logs" / "cycle.lock"):
                pass
        code, found = run(paths, batch)
    assert code == 0 and batch.calls == [] and found == []
    run(paths, batch)                                              # the lock is released afterwards
    assert batch.calls


def test_push_retries_and_skips_when_nothing_is_new(paths):
    assert cycle.push(paths, lambda m: None, FakeGit(fail={"push": 1}), wait_s=0)
    git = FakeGit(fail={"push": 5})
    assert not cycle.push(paths, lambda m: None, git, tries=3, wait_s=0) and git.count("push") == 3
    git = FakeGit(ahead="0")
    assert cycle.push(paths, lambda m: None, git) and git.count("pull") == 0


def test_finish_interrupted_keeps_finished_work_and_drops_the_rest(tmp_path):
    root = tmp_path
    paths = Paths.under(root)

    def g(*args):
        return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True).stdout

    g("init", "-q")
    g("config", "user.email", "test@example.com")
    g("config", "user.name", "test")
    g("config", "core.autocrlf", "false")
    for d in ("strategies", "pipeline/queue", "pipeline/review"):
        (root / d).mkdir(parents=True)
        (root / d / ".keep").write_text("")
    paths.runs.write_text("")
    g("add", "-A")
    g("commit", "-qm", "init")

    for sid in ("done-x-2026", "half-y-2026"):                    # the run was killed during half-y's gate
        (paths.strategies / sid).mkdir()
        (paths.strategies / sid / "meta.json").write_text("{}")
    append_jsonl(paths.runs, [{"key": "k1", "id": "done-x-2026", "outcome": "published"}])
    cycle.finish_interrupted(paths, lambda m: None)

    assert (paths.strategies / "done-x-2026" / "meta.json").exists()
    assert not (paths.strategies / "half-y-2026").exists()        # never passed the gate: processed again later
    assert g("status", "--porcelain") == ""
    assert g("log", "-1", "--format=%s").strip() == "pipeline: done-x-2026"


def test_an_interrupted_rewrite_goes_back_to_the_committed_version(paths):
    root = paths.root
    for d in ("strategies/kept-2020", "strategies/half-2021", "pipeline/queue", "pipeline/review"):
        (root / d).mkdir(parents=True, exist_ok=True)
        (root / d / "meta.json").write_text("old")
    append_jsonl(paths.runs, [{"key": k, "id": k, "outcome": "published"} for k in ("kept-2020", "half-2021")])

    def g(*args):
        return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True).stdout

    g("init", "-q")
    g("config", "user.email", "test@example.com")
    g("config", "user.name", "test")
    g("config", "core.autocrlf", "false")
    g("add", "-A")
    g("commit", "-qm", "init")
    for sid in ("kept-2020", "half-2021"):
        (paths.strategies / sid / "meta.json").write_text("new")
    append_jsonl(paths.runs, [{"key": "kept-2020", "id": "kept-2020", "entry": "kept-2020", "outcome": "published"}])
    cycle.finish_interrupted(paths, lambda m: None)
    assert (paths.strategies / "kept-2020" / "meta.json").read_text() == "new"     # it had passed the gate
    assert (paths.strategies / "half-2021" / "meta.json").read_text() == "old"
    assert g("status", "--porcelain") == ""


def test_full_texts_are_found_by_a_job_of_their_own_and_pushed_in_batches(paths, monkeypatch):
    found, order = [3, 3, 1], []

    def web(p, papers, llm, limit, max_minutes, log):
        order.append("web")
        append_jsonl(p.texts, [{"key": f"k{len(order)}-{i}"} for i in range(found.pop(0))])

    monkeypatch.setattr(cycle, "WEB_BATCH", 3)
    monkeypatch.setattr(cycle.texts, "look_web", web)
    monkeypatch.setattr(cycle.texts, "look", lambda *a, **k: order.append("catalogues"))
    git = FakeGit()
    assert cycle.find_texts(paths, lambda m: None, run_git=git, web=object(), archive=lambda p: order.append("archive")) == 0
    assert order == ["archive", "web", "web", "web", "catalogues"] and git.count("push") == 5     # short batch: nothing left
    order.clear()
    times = iter([0.0] + [99 * 60.0] * 9)
    cycle.find_texts(paths, lambda m: None, max_minutes=90, run_git=FakeGit(), web=object(), clock=lambda: next(times),
                     archive=lambda p: None)
    assert order == []


def test_machines_share_the_papers_and_only_pull_for_new_ones(paths):
    seen = []
    git = FakeGit()
    cycle.run(paths, batch=lambda p, shard, **kw: seen.append(shard) or [], run_git=git, log=lambda m: None, shard=(2, 4),
              track=lambda log: None, chain=lambda log: None)
    assert seen == [(2, 4)] and git.count("pull") == 3       # at the start, instead of discovering, and with the push
