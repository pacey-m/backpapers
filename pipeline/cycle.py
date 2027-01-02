"""The scheduled pipeline run: ``python -m pipeline cycle``.

GitHub Actions starts it once a day (.github/workflows/pipeline.yml, with ``--max-minutes``
because a job ends after 6 hours). It also runs on a computer or server in its own clone
(``pipeline/local_setup.ps1``, ``pipeline/server_setup.sh``; see pipeline/README.md). One cycle:

1. tidies up after an interrupted run (commits finished work, drops a strategy folder that never
   passed the gate), then ``git pull --rebase``; ``pip install`` when requirements.txt changed;
2. discovers new papers (no AI, a few minutes). Free full texts that are still missing are looked for
   by a job of its own (:func:`find_texts`, texts.yml); a new paper's is looked for when it is read;
3. processes every new paper (process.is_new: published at most settings.NEW_PAPERS_DAYS
   days before it was found), in batches of settings.DAILY_LIMIT; after each batch it commits
   (strategies/ and the queue, nothing else) and pushes, so an interruption loses at most one
   batch. When strategies were pushed, it starts the daily run on GitHub (start_tracking) at the
   end, and every TRACK_EVERY_MINUTES of a long run: that backtests them, starts their live
   record and puts them on the website;
4. with ``--backlog N``, then up to N older papers, first the library entries that were written from
   an abstract and are now rewritten from the whole paper, still taking newly found papers first
   (discovery runs again every DISCOVER_EVERY_HOURS during a long run).

On GitHub four machines share the papers (``--shard K/4``: always the same papers on the same machine, all
strategies of one paper together), after a job that only discovers (``--limit 0``); a machine pulls where
a lone run would discover.

It stops cleanly at the Claude usage limit; whatever is left waits for the next cycle. Only one
cycle runs at a time (an OS file lock in logs/, released even if the process dies). Everything
is logged to logs/pipeline-<date>.log.
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import sys
import time
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from functools import partial
from pathlib import Path
from typing import Callable, Iterator, TextIO
from zoneinfo import ZoneInfo

from pipeline import discover, metrics, process, settings, texts, tokens
from pipeline.llm import LLM, ClaudeCLI
from pipeline.store import Paths, read_jsonl, write_text

Log = Callable[[str], None]
Git = Callable[..., subprocess.CompletedProcess]
Batch = Callable[..., list[dict]]

DISCOVER_EVERY_HOURS = 3      # a long backlog run looks for new papers this often
WEB_BATCH = 100               # the search for full texts pushes what it found this often
TEXTS_MINUTES = 120           # looking for free full texts in the open catalogues, per run
TRACK_EVERY_MINUTES = 90      # a long run puts its new strategies on the website this often
PUSH_TRIES = 3
TRACKING_WORKFLOW = "daily.yml"   # .github/workflows/daily.yml: track.py, the only writer of ledger/
PIPELINE_WORKFLOW = "pipeline.yml"   # this run's own workflow (start_next_run)


class Busy(RuntimeError):
    """Another pipeline run holds the lock."""


@contextmanager
def lock(path: Path) -> Iterator[None]:
    """Hold an exclusive OS lock on ``path``; raises Busy if another process holds it.

    The OS releases the lock when the process ends, so a crash never leaves a stale lock.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    fh = open(path, "a+")
    locked = False
    try:
        try:
            if sys.platform == "win32":
                import msvcrt
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            locked = True
        except OSError as exc:
            raise Busy(f"another pipeline run is in progress ({path})") from exc
        yield
    finally:
        if locked and sys.platform == "win32":
            import msvcrt
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
        fh.close()


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    """Run git in ``root`` and capture its output (never raises on a git error)."""
    return subprocess.run(["git", *args], cwd=str(root), capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


def _tail(p: subprocess.CompletedProcess) -> str:
    return ((p.stderr or "") + (p.stdout or "")).strip()[-400:]


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else ""


def finish_interrupted(paths: Paths, log: Log, run_git: Git = git) -> None:
    """Clean up after a run that was killed (PC shut down, Windows Update restart...).

    A strategy folder that is not committed and has no published / not_replicable record in
    runs.jsonl never passed the gate: it is deleted (its paper is not marked done, so it is
    processed again). A library entry whose rewrite did not get that far goes back to the committed
    version. Then the finished work is committed.
    """
    root = paths.root
    if (root / ".git" / "rebase-merge").exists() or (root / ".git" / "rebase-apply").exists():
        run_git(root, "rebase", "--abort")
        log("aborted a rebase left by an interrupted run")
    shutil.rmtree(paths.staging, ignore_errors=True)
    if not run_git(root, "status", "--porcelain").stdout.strip():
        return
    latest = {r["id"]: r for r in read_jsonl(paths.runs) if r.get("id")}
    passed = {i for i, r in latest.items() if r.get("outcome") in ("published", "not_replicable", "retired", "loose")}
    rewritten = {r["entry"] for r in latest.values() if r.get("entry") and r["id"] in passed}
    recovered = []
    status = run_git(root, "status", "--porcelain", "--untracked-files=normal", "--", "strategies").stdout
    for line in status.splitlines():
        rel = Path(line[3:].strip().strip('"').rstrip("/"))
        if not line.startswith("??") and len(rel.parts) == 3 and rel.parts[1] not in rewritten:
            run_git(root, "checkout", "HEAD", "--", rel.as_posix())
            log(f"put {rel.as_posix()} back: an interrupted run was rewriting it")
        if not line.startswith("??") or len(rel.parts) != 2:
            continue
        if rel.parts[1] in passed:
            recovered.append(rel.parts[1])
        else:
            shutil.rmtree(root / rel, ignore_errors=True)
            log(f"removed {rel.as_posix()}: an interrupted run left it before it passed the gate")
    if recovered:
        log(f"finishing an interrupted run: {', '.join(recovered)}")
    process.git_commit(paths, recovered, log)


def update(paths: Paths, log: Log, run_git: Git = git) -> bool:
    """``git pull --rebase`` (local commits win a conflict); pip install if requirements.txt changed.

    Returns False when the clone cannot be brought up to date (offline, conflict): the cycle
    then stops and the next one tries again.
    """
    req = paths.root / "requirements.txt"
    before = _digest(req)
    p = run_git(paths.root, "pull", "--rebase", "-X", "theirs")
    if p.returncode != 0:
        run_git(paths.root, "rebase", "--abort")
        log(f"git pull failed, so this run stops here (the next one retries): {_tail(p)}")
        return False
    if _digest(req) != before:
        log("requirements.txt changed: pip install -r requirements.txt")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", str(req)], cwd=str(paths.root))
    return True


def push(paths: Paths, log: Log, run_git: Git = git, tries: int = PUSH_TRIES, wait_s: float = 30) -> bool:
    """Push the local commits, rebasing onto what GitHub got meanwhile (e.g. the daily ledger rows).

    The append-only queue files merge line by line (.gitattributes ``merge=union``).
    """
    ahead = run_git(paths.root, "rev-list", "--count", "@{u}..HEAD")
    if ahead.returncode == 0 and ahead.stdout.strip() == "0":
        return True                   # nothing new to send
    for attempt in range(1, tries + 1):
        p = run_git(paths.root, "pull", "--rebase", "-X", "theirs")
        if p.returncode != 0:
            run_git(paths.root, "rebase", "--abort")
        else:
            p = run_git(paths.root, "push")
            if p.returncode == 0:
                log("pushed to GitHub")
                return True
        log(f"push attempt {attempt} failed: {_tail(p)}")
        if attempt < tries:
            time.sleep(wait_s * attempt)
    log("could not push; the commits stay in this clone and go out with the next run")
    return False


def unpushed_strategies(paths: Paths, run_git: Git = git) -> bool:
    """True if the local commits not yet on GitHub add or change anything in strategies/."""
    p = run_git(paths.root, "diff", "--name-only", "@{u}..HEAD", "--", "strategies")
    return p.returncode == 0 and bool(p.stdout.strip())


def start_tracking(log: Log, run_cmd: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> None:
    """Ask GitHub to run the daily ledger job (TRACKING_WORKFLOW) now.

    A strategy starts its live record only when track.py registers it, and GitHub starts
    scheduled runs hours late or skips them, so the pipeline starts the job itself after it
    publishes strategies. track.py is idempotent: an extra run appends nothing twice. Only on
    GitHub Actions with a token (GH_TOKEN, permission ``actions: write``); elsewhere it does
    nothing. A failure is logged, never fatal.
    """
    p = _dispatch(TRACKING_WORKFLOW, run_cmd)
    if p is None:
        return
    if p.returncode == 0:
        log(f"started {TRACKING_WORKFLOW}, so the new strategies enter the live ledger")
    else:
        log(f"could not start {TRACKING_WORKFLOW} (the next scheduled run registers the new strategies): {_tail(p)}")


def _dispatch(workflow: str, run_cmd: Callable[..., subprocess.CompletedProcess]) -> subprocess.CompletedProcess | None:
    """``gh workflow run <workflow>`` on GitHub Actions with a token; None elsewhere (nothing done)."""
    if os.environ.get("GITHUB_ACTIONS") != "true" or not os.environ.get("GH_TOKEN") or not shutil.which("gh"):
        return None
    repo = os.environ.get("GITHUB_REPOSITORY")
    return run_cmd(["gh", "workflow", "run", workflow, *(["--repo", repo] if repo else [])],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")


def chaining_on(now: datetime | None = None) -> bool:
    """Self-chaining switch: OFF unless the environment's CHAIN_RUNS says otherwise.

    ``yes``: on. A date ``YYYY-MM-DD``: on through that UTC day, then off by itself (the owner
    asked for maximum production until a given day, 2026-12-21). A date and time with an offset
    (``2026-12-23T20:00-08:00``): on until that moment (the owner, 2026-12-23: "until 8pm",
    when the weekly Claude limit resets). Anything else: off. Turning chaining on is the owner's
    decision; pipeline.yml passes the repository variable CHAIN_RUNS, or the value written there.
    """
    value = os.environ.get("CHAIN_RUNS", "").strip().lower()
    if value == "yes":
        return True
    now = now or datetime.now(timezone.utc)
    if "t" in value:
        try:
            until = datetime.fromisoformat(value.upper().replace("Z", "+00:00"))
        except ValueError:
            return False
        if until.tzinfo is None:
            until = until.replace(tzinfo=timezone.utc)
        return now < until
    try:
        day = date.fromisoformat(value)
    except ValueError:
        return False
    return now.astimezone(timezone.utc).date() <= day


def start_next_run(log: Log, run_cmd: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> None:
    """Start the next pipeline run now (PIPELINE_WORKFLOW), instead of waiting for the schedule.

    The schedule starts one run a day. With chaining on
    (:func:`chaining_on`), a run that used its whole time budget with papers still waiting
    starts the next one itself; GitHub queues it behind this run (one at a time). Otherwise
    nothing happens and the schedule carries on. A failure is logged, never fatal.
    """
    if not chaining_on():
        return
    p = _dispatch(PIPELINE_WORKFLOW, run_cmd)
    if p is None:
        return
    if p.returncode == 0:
        log(f"papers are still waiting: started the next {PIPELINE_WORKFLOW} run")
    else:
        log(f"could not start the next {PIPELINE_WORKFLOW} run (the schedule carries on): {_tail(p)}")


def _stopped(recs: list[dict]) -> bool:
    """True if Claude refused (usage limit, login): stop the whole cycle."""
    return any(r.get("stage") == "llm" for r in recs)


def _is_usage_limit(reason: str) -> bool:
    """True if a Claude refusal is the subscription's usage limit (normal: the next run carries on)."""
    return bool(re.search(r"limit|quota|rate.?limit|too many requests|\b429\b|overloaded", reason, re.I))


_RESET = re.compile(r"resets\s+(?:at\s+)?(?:([A-Z][a-z]{2})[a-z]*\s+(\d{1,2})(?:,|\s+at)?\s+)?(\d{1,2})(?::(\d\d))?\s*([ap]m)"
                    r"(?:\s*\(([\w/+-]+)\))?", re.I)


def reset_time(reason: str, now: datetime | None = None) -> datetime | None:
    """When the usage limit in Claude's message is over ("... limit · resets 6:20am (UTC)", or with a day,
    "resets Jan 5, 3am (UTC)"), in UTC; None if the message does not say."""
    m = _RESET.search(reason)
    if not m:
        return None
    month, day, hour, minute, half, zone = m.groups()
    try:
        here = (now or datetime.now(timezone.utc)).astimezone(ZoneInfo(zone or "UTC"))
        at = here.replace(hour=int(hour) % 12 + (12 if half.lower() == "pm" else 0), minute=int(minute or 0),
                          second=0, microsecond=0)
        if month:
            at = at.replace(month=datetime.strptime(month.title(), "%b").month, day=int(day))
            if at < here - timedelta(days=180):
                at = at.replace(year=at.year + 1)
        elif at <= here:
            at += timedelta(days=1)
    except (ValueError, KeyError):      # no such day or time zone
        return None
    return at.astimezone(timezone.utc)


def resume_later(paths: Paths, refusals: list[str], log: Log, now: datetime | None = None) -> None:
    """Note when the usage limit is over (queue/resume_at.txt): resume.yml starts the next run then (owner,
    2027-01-02). Only with chaining on, the owner's one switch for runs that start runs."""
    at = next((t for r in reversed(refusals) if (t := reset_time(r, now))), None)
    if at is None or not chaining_on(now):
        return
    write_text(paths.queue / "resume_at.txt", f"{at:%Y-%m-%dT%H:%M}Z\n")
    log(f"the limit is over at {at:%Y-%m-%d %H:%M} UTC: the next run starts then")


def process_all(paths: Paths, log: Log, backlog: bool, limit: int | None, batch: Batch,
                publish: Callable[[], None], model: str | None,
                minutes_left: Callable[[], float | None] = lambda: None) -> tuple[int, bool]:
    """Process pending papers in batches of settings.DAILY_LIMIT, publishing after each batch.

    ``minutes_left()`` is the time budget still left (None: no budget); no paper is started
    once it is used up. Returns (papers sent to Claude, stopped at the usage limit).
    """
    done = 0
    while limit is None or done < limit:
        left = minutes_left()
        if left is not None and left <= 0:
            break
        n = settings.DAILY_LIMIT if limit is None else min(settings.DAILY_LIMIT, limit - done)
        recs = batch(paths, limit=n, commit=True, backlog=backlog, max_minutes=left, log=log, model=model)
        counted = [r for r in recs if r.get("outcome") != "no_text"]
        done += len(counted)
        if recs:
            publish()
        if _stopped(recs):
            return done, True
        if len(counted) < n:          # the queue ran dry
            break
    return done, False


def find_texts(paths: Paths, log: Log = print, max_minutes: float = 300, run_git: Git = git,
               web: LLM | None = None, clock: Callable[[], float] = time.monotonic,
               archive: Callable[[Paths], object] | None = None) -> int:
    """Queue the older papers worth copying (discover.search_archive, once each), then look for the full texts
    still missing and push what was found every WEB_BATCH papers (texts.yml, a job of its own, so reading papers
    never waits for it): on the web by Claude, then in the open catalogues (no AI)."""
    if not update(paths, log, run_git):
        return 1
    if web is None:
        web = ClaudeCLI(settings.WEB_MODEL, timeout=settings.WEB_TIMEOUT_S, effort=settings.WEB_EFFORT, web=True)
        tokens.watch(web, paths, "find", {})
    started, pushed = clock(), True
    left = lambda: max_minutes - (clock() - started) / 60  # noqa: E731

    def save() -> bool:
        if run_git(paths.root, "status", "--porcelain", "--", "pipeline/queue").stdout.strip():
            process.git_commit(paths, [], log)
        return push(paths, log, run_git)

    (archive or partial(discover.search_archive, log=log))(paths)
    pushed = save()
    # first the papers that promise an exact copy, last those only on SSRN or Zenodo: few have a copy elsewhere
    papers = sorted(process.without_text(paths), key=lambda c: (
        not discover.is_copyable(c), str(c.get("doi") or "").startswith(("10.2139/", "10.5281/"))))
    for _ in range(0, settings.WEB_PER_RUN, WEB_BATCH):
        if left() <= 0:
            break
        before = len(read_jsonl(paths.texts))
        texts.look_web(paths, papers, web, limit=WEB_BATCH, max_minutes=left(), log=log)
        pushed = save()
        if len(read_jsonl(paths.texts)) - before < WEB_BATCH:      # all searched for, or Claude's usage limit
            break
    if left() > 0:
        texts.look(paths, process.without_text(paths), max_minutes=min(left(), TEXTS_MINUTES), log=log)
        pushed = save()
    return 0 if pushed else 1


def run(paths: Paths | None = None, limit: int | None = None, backlog: int = 0, do_push: bool = True,
        model: str | None = settings.MODEL, log: Log = print, run_git: Git = git,
        batch: Batch = process.run_batch, find: Callable[[Paths], object] | None = None,
        max_minutes: float | None = None, shard: tuple[int, int] | None = None, clock: Callable[[], float] = time.monotonic,
        track: Callable[[Log], None] = start_tracking,
        chain: Callable[[Log], None] = start_next_run) -> int:
    """One cycle (see the module docstring). Returns a process exit code (0 = fine).

    ``max_minutes``: start no paper after this many minutes (GitHub Actions jobs end at 6 hours).
    ``track``: called after pushes that brought new strategies: at the end, and at most every
    TRACK_EVERY_MINUTES before that (start_tracking).
    ``chain``: called at the end when the time budget ran out while Claude still answered
    (papers are waiting): start_next_run.
    """
    paths = paths or Paths.default()
    if shard:
        batch = partial(batch, shard=shard)
        find = find or (lambda p: update(p, log, run_git))
    find = find or discover.run
    t_start = clock()
    answered, refusals = [0], []        # papers Claude answered; why Claude refused
    untracked, last_track = [False], [t_start]      # strategies pushed since the daily run was last started

    def noted_batch(*args, **kwargs) -> list[dict]:
        recs = batch(*args, **kwargs)
        for r in recs:
            if r.get("stage") == "llm" and r.get("outcome") == "error":
                refusals.append(str(r.get("reason") or ""))
            elif r.get("outcome") != "no_text":
                answered[0] += 1
        return recs

    def minutes_left() -> float | None:
        return None if max_minutes is None else max_minutes - (clock() - t_start) / 60

    def out_of_time() -> bool:
        left = minutes_left()
        return left is not None and left <= 0

    def publish(final: bool = False) -> None:
        if not do_push:
            return
        new = unpushed_strategies(paths, run_git)
        if push(paths, log, run_git) and new:
            untracked[0] = True
        if untracked[0] and (final or clock() - last_track[0] >= TRACK_EVERY_MINUTES * 60):
            track(log)
            untracked[0], last_track[0] = False, clock()

    def look() -> None:
        try:
            find(paths)
        except Exception as exc:  # discovery failing must not block processing the queue
            log(f"discover failed: {type(exc).__name__}: {exc}")

    try:
        with lock(paths.root / "logs" / "cycle.lock"):
            started = clock()
            finish_interrupted(paths, log, run_git)
            if do_push and not update(paths, log, run_git):
                return 1
            look()
            n_new, stopped = process_all(paths, log, False, limit, noted_batch, publish, model, minutes_left)
            log(f"new papers processed: {n_new}")
            n_old = 0
            last_look = clock()
            while backlog and not stopped and n_old < backlog and not out_of_time():
                if clock() - last_look >= DISCOVER_EVERY_HOURS * 3600:
                    look()
                    last_look = clock()
                    _, stopped = process_all(paths, log, False, None, noted_batch, publish, model, minutes_left)
                    if stopped:
                        break
                k = min(settings.DAILY_LIMIT, backlog - n_old)
                got, stopped = process_all(paths, log, True, k, noted_batch, publish, model, minutes_left)
                n_old += got
                if got < k and not stopped and not out_of_time():
                    break                 # nothing left in the backlog
            if backlog:
                log(f"backlog papers processed: {n_old}")
            if stopped:
                log("stopped at the Claude usage limit (or a login problem); the rest waits for the next run")
                if do_push:
                    resume_later(paths, refusals, log)
            elif out_of_time():
                log(f"time budget of {max_minutes:g} minutes used; the rest waits for the next run")
            if run_git(paths.root, "status", "--porcelain", "--", "pipeline/queue").stdout.strip():
                process.git_commit(paths, [], log)
            publish(final=True)
            log(f"cycle finished in {(clock() - started) / 60:.0f} min")
            # A full run whose papers Claude still answered: more are waiting, so start the next
            # run now (never after the usage limit, an empty queue or a short run: no loop). Full
            # means the time budget used or the backlog quota reached (2026-12-23: a run did its
            # 100 backlog papers in 49 minutes and nothing ran for hours while chaining was on).
            full = out_of_time() or bool(backlog and n_old >= backlog)
            if not stopped and answered[0] and full and do_push:
                chain(log)
            if stopped and not answered[0] and refusals and not any(_is_usage_limit(r) for r in refusals):
                # Not the usage limit, and nothing got through: most likely the login (the
                # CLAUDE_CODE_OAUTH_TOKEN secret lasts a year). Fail the run so GitHub emails the owner.
                log("Claude refused every call, and not because of the usage limit: renew the login "
                    "(`python -m pipeline setup-token`, then the CLAUDE_CODE_OAUTH_TOKEN secret). "
                    f"Claude said: {refusals[-1][:300]}")
                return 1
            return 0
    except Busy as exc:
        log(f"{exc}: nothing to do")
        return 0


class _Tee:
    """Write to the console (if any) and to the log file."""

    def __init__(self, *streams: TextIO | None) -> None:
        self.streams = [s for s in streams if s is not None]

    def write(self, s: str) -> int:
        for st in self.streams:
            st.write(s)
            st.flush()
        return len(s)

    def flush(self) -> None:
        for st in self.streams:
            st.flush()


def paused_until(root: Path, now: datetime | None = None) -> datetime | None:
    """The end of the pause in pipeline/paused_until.txt (a time with offset), or None once over."""
    path = root / "pipeline" / "paused_until.txt"
    if not path.exists():
        return None
    until = datetime.fromisoformat(path.read_text(encoding="utf-8").strip())
    return until if (now or datetime.now(until.tzinfo)) < until else None


def main(limit: int | None, backlog: int, do_push: bool, model: str | None,
         max_minutes: float | None = None, anywhere: bool = False, shard: tuple[int, int] | None = None) -> int:
    """Entry point for ``python -m pipeline cycle``: log to logs/pipeline-<date>.log and run.

    Does nothing when the configured host (pipeline/host.py) is elsewhere, unless ``anywhere``.
    """
    from pipeline import host
    paths = Paths.default()
    if not anywhere and not host.allowed(paths.root):
        print(host.refusal(paths.root))
        return 0
    if until := paused_until(paths.root):
        print(f"the pipeline is paused until {until:%Y-%m-%d %H:%M} UTC (pipeline/paused_until.txt)")
        return 0
    logs = paths.root / "logs"
    logs.mkdir(exist_ok=True)
    with open(logs / f"pipeline-{datetime.now():%Y-%m-%d}.log", "a", encoding="utf-8") as fh:
        out, err = sys.stdout, sys.stderr
        sys.stdout = sys.stderr = _Tee(out, fh)  # type: ignore[assignment]
        try:
            def log(msg: str) -> None:
                print(f"{datetime.now():%H:%M:%S} {msg}")

            log(f"=== cycle start: new papers{'' if limit is None else f' (up to {limit})'}"
                f"{f', then up to {backlog} backlog papers' if backlog else ''}")
            code = run(paths, limit=limit, backlog=backlog, do_push=do_push, model=model, log=log,
                       max_minutes=max_minutes, shard=shard)
            print(metrics.report(paths))
            return code
        finally:
            sys.stdout, sys.stderr = out, err
