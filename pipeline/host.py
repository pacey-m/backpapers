"""Where the scheduled work runs: on GitHub Actions or on the owner's Windows computer.

``python -m pipeline host`` shows the current host; ``python -m pipeline host pc`` or
``python -m pipeline host github`` switches (run it from the main repo folder, on the computer).

GitHub (the default) needs a public repo: the AI pipeline alone uses about 4 hours of Actions
time per run, far beyond the 2,000 free minutes a month of a private repo. The PC keeps the code
private but must be on (and logged in) for work to happen. Cloudflare builds the site from
every push either way.

The host is written in ``pipeline/host.txt``. Switching:

1. writes it, and in the workflows (pipeline, daily, ci, health) comments out (``pc``) or restores
   (``github``) the automatic triggers between ``# host:github-only`` and ``# host:end``, so a
   private repo spends no minutes; "Run workflow" by hand stays possible;
2. commits and pushes those files;
3. on ``pc``: ``pipeline/local_setup.ps1 -Daily`` clones the repo (and the private data vault)
   outside OneDrive and registers two Windows tasks, "Backpapers pipeline" (``cycle`` every
   hour, at most CYCLE_MINUTES each) and "Backpapers daily" (``python -m pipeline daily`` after
   the US close on weekdays); on ``github``: removes those tasks.

Runs check the file too, so the work never happens in both places (CLAUDE.md: never run the
pipeline in two places at once): ``cycle`` and ``track.py`` on GitHub do nothing while the
host is ``pc``, and the PC's ``cycle`` / ``daily`` do nothing while it is ``github``.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
HOST_FILE = Path("pipeline") / "host.txt"
HOSTS = ("github", "pc")
WORKFLOWS = [Path(".github/workflows") / n for n in ("pipeline.yml", "daily.yml", "ci.yml", "health.yml", "resume.yml",
                                                  "texts.yml")]
START, END, OFF = "# host:github-only", "# host:end", "#pc# "
TASKS = ("Backpapers pipeline", "Backpapers daily")
CYCLE_MINUTES = 50          # the PC's hourly cycle starts no paper after this (the daily job waits for it)
BACKLOG_PER_RUN = 100
LOCK_WAIT_MINUTES = 240     # the daily job waits this long for a running cycle to finish

Run = Callable[..., subprocess.CompletedProcess]
Log = Callable[[str], None]


def current(root: Path = ROOT) -> str:
    """The configured host ("github" or "pc"); "github" if the file is missing or unclear."""
    try:
        value = (root / HOST_FILE).read_text(encoding="utf-8").split("#")[0].strip().lower()
    except OSError:
        return "github"
    return value if value in HOSTS else "github"


def here() -> str:
    """Where this process runs: "github" on GitHub Actions, otherwise "pc"."""
    return "github" if os.environ.get("GITHUB_ACTIONS") == "true" else "pc"


def allowed(root: Path = ROOT) -> bool:
    """True if scheduled work should run here (the configured host is where we are)."""
    return current(root) == here()


def refusal(root: Path = ROOT) -> str:
    """The message a run prints when it is on the wrong host."""
    return (f"hosting is set to '{current(root)}' (pipeline/host.txt), and this run is on '{here()}': "
            "nothing to do here (switch with `python -m pipeline host github|pc`)")


def toggle_triggers(text: str, on: bool) -> str:
    """Comment out (``on=False``) or restore the lines between the host markers of a workflow."""
    out, inside = [], False
    for line in text.splitlines(keepends=True):
        stripped = line.strip()
        if stripped.startswith(START):
            inside = True
        elif stripped.startswith(END):
            inside = False
        elif inside and stripped:
            indent = line[: len(line) - len(line.lstrip())]
            body = line.lstrip()
            if body.startswith(OFF):
                body = body[len(OFF):]
            line = indent + (body if on else OFF + body)
        out.append(line)
    if inside:
        raise ValueError(f"'{START}' without '{END}'")
    return "".join(out)


def write_host(root: Path, target: str) -> list[Path]:
    """Write host.txt and the workflows' triggers for ``target``; returns the files changed."""
    changed = []
    host_file = root / HOST_FILE
    text = (f"{target}\n# Where the scheduled work runs: github or pc. Switch with "
            "`python -m pipeline host github|pc` (pipeline/host.py), never by hand.\n")
    if not host_file.exists() or host_file.read_text(encoding="utf-8") != text:
        host_file.write_text(text, encoding="utf-8", newline="\n")
        changed.append(HOST_FILE)
    for rel in WORKFLOWS:
        path = root / rel
        if not path.exists():
            continue
        old = path.read_text(encoding="utf-8")
        new = toggle_triggers(old, target == "github")
        if new != old:
            path.write_text(new, encoding="utf-8", newline="\n")
            changed.append(rel)
    return changed


def _git(root: Path, run: Run, *args: str) -> subprocess.CompletedProcess:
    return run(["git", *args], cwd=str(root), capture_output=True, text=True, encoding="utf-8", errors="replace")


def _windows_tasks(root: Path, target: str, run: Run, log: Log) -> bool:
    """Register (pc) or remove (github) the Windows tasks. False if that failed."""
    if sys.platform != "win32":
        log("not Windows: set up the scheduled runs here by hand (pipeline/server_setup.sh on Linux)")
        return target == "github"
    if target == "pc":
        script = root / "pipeline" / "local_setup.ps1"
        cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script),
               "-EveryHours", "1", "-Backlog", str(BACKLOG_PER_RUN), "-MaxMinutes", str(CYCLE_MINUTES), "-Daily"]
    else:
        names = ", ".join(f"'{t}'" for t in TASKS)
        cmd = ["powershell", "-NoProfile", "-Command",
               f"foreach ($t in @({names})) {{ Unregister-ScheduledTask -TaskName $t -Confirm:$false "
               "-ErrorAction SilentlyContinue }"]
    p = run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    for line in ((p.stdout or "") + (p.stderr or "")).strip().splitlines():
        log(f"  {line}")
    return p.returncode == 0


def switch(target: str, root: Path = ROOT, run: Run = subprocess.run, log: Log = print) -> int:
    """Move the scheduled work to ``target`` (see the module docstring). Returns an exit code."""
    target = target.strip().lower()
    if target not in HOSTS:
        log(f"unknown host '{target}': use one of {', '.join(HOSTS)}")
        return 2
    was = current(root)
    pulled = _git(root, run, "pull", "--rebase", "--autostash")
    if pulled.returncode != 0:
        log(f"git pull failed, nothing changed: {(pulled.stderr or pulled.stdout).strip()[-300:]}")
        return 1
    changed = write_host(root, target)
    if changed:
        _git(root, run, "add", "--", *[str(p) for p in changed])
        msg = f"Hosting: scheduled work runs on {'GitHub Actions' if target == 'github' else 'the PC'}"
        c = _git(root, run, "commit", "-m", msg, "--", *[str(p) for p in changed])
        if c.returncode != 0:
            log(f"git commit failed: {(c.stderr or c.stdout).strip()[-300:]}")
            return 1
        p = _git(root, run, "push")
        if p.returncode != 0:
            log(f"git push failed ({(p.stderr or p.stdout).strip()[-300:]}); push by hand, then run this again")
            return 1
        log(f"pushed: {', '.join(str(c) for c in changed)}")
    else:
        log(f"host files already say '{target}'")
    if not _windows_tasks(root, target, run, log):
        log("the Windows tasks could not be set up; see the messages above")
        return 1
    if target == "pc":
        log("now on the PC: the pipeline runs every hour and the daily ledger after the US close, while "
            "this computer is on and you are logged in. GitHub's automatic runs are off.")
    else:
        log("now on GitHub Actions: the Windows tasks are removed and the automatic runs are back "
            "(the repo must be public for the pipeline's minutes).")
    if was != target:
        log(f"switched from '{was}' to '{target}'")
    return 0


def daily(root: Path = ROOT, run: Run = subprocess.run, log: Log = print, force: bool = False,
          sleep: Callable[[float], None] = time.sleep) -> int:
    """The PC's version of .github/workflows/daily.yml: pull, track.py, push ledger/, publish the results.

    Waits for a running ``cycle`` (same lock, same folder) up to LOCK_WAIT_MINUTES. The private
    data vault next to this folder (``../backpapers-data``) is pulled first for today's prices.
    """
    from pipeline import cycle
    if not force and not allowed(root):
        log(refusal(root))
        return 0
    lock_path = root / "logs" / "cycle.lock"
    waited = 0.0
    while True:
        try:
            with cycle.lock(lock_path):
                return _daily(root, run, log)
        except cycle.Busy:
            if waited >= LOCK_WAIT_MINUTES:
                log(f"a pipeline cycle has held the lock for {LOCK_WAIT_MINUTES} minutes; try again later")
                return 1
            sleep(60)
            waited += 1


def _daily(root: Path, run: Run, log: Log) -> int:
    pulled = _git(root, run, "pull", "--rebase", "--autostash")
    if pulled.returncode != 0:
        log(f"git pull failed: {(pulled.stderr or pulled.stdout).strip()[-300:]}")
        return 1
    vault = root.parent / "backpapers-data"
    if (vault / ".git").exists():
        v = _git(vault, run, "pull", "--ff-only")
        log("data vault updated" if v.returncode == 0 else f"data vault pull failed: {(v.stderr or '').strip()[-200:]}")
    t = run([sys.executable, "track.py"], cwd=str(root))
    if t.returncode != 0:
        log(f"track.py failed (exit {t.returncode})")
        return 1
    _git(root, run, "add", "ledger")
    if _git(root, run, "diff", "--cached", "--quiet").returncode != 0:
        _git(root, run, "commit", "-m", f"daily: live records {datetime.now(timezone.utc):%Y-%m-%d}")
        for _ in range(5):
            if _git(root, run, "push").returncode == 0:
                log("pushed the live records")
                break
            if _git(root, run, "pull", "--rebase").returncode != 0:     # the pipeline pushed meanwhile
                _git(root, run, "rebase", "--abort")
        else:
            log("could not push; the next run tries again")
            return 1
    return run([sys.executable, "-m", "engine.publish", "push"], cwd=str(root)).returncode
