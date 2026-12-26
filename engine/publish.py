"""Publish the website's data, and decide whether there is anything new to compute.

    python -m engine.publish plan [--vault DIR]   is anything new? (GitHub: writes go=true/false)
    python -m engine.publish push [--partial]     put site/ and results/ on the branch ``live``
    python -m engine.publish fetch                copy the published results/ into this folder

results/ is rebuilt whole by every daily run, so its history is worth nothing and would grow the
repository by gigabytes. It is therefore not on main: the branch ``live`` holds the website's code
and the latest results in ONE commit, replaced each time. Cloudflare builds the website from it.

``results/state.json`` on ``live`` remembers what the published results were made from
(:func:`inputs`), so a scheduled run on unchanged inputs ends after a few seconds.

Only the standard library is used here: ``plan`` runs before anything is installed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRANCH = "live"
STATE = "results/state.json"
#: What results/ depends on, besides the market data.
CODE = ("strategies", "engine", "schemas", "site", "track.py", "requirements.txt")
#: Days in a row without a complete run before the run fails, so that GitHub emails the owner.
MAX_DAYS_INCOMPLETE = 3


def git(*args: str, root: Path = ROOT, env: dict | None = None, check: bool = True) -> str:
    """The output of a git command in ``root``. Raises RuntimeError with git's message if it fails."""
    p = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=os.environ | (env or {}))
    if check and p.returncode != 0:
        raise RuntimeError(f"git {args[0]} failed: {(p.stderr or p.stdout).strip()[-500:]}")
    return p.stdout.strip() if p.returncode == 0 else ""


def inputs(vault: Path | None, root: Path = ROOT, code: str = "HEAD") -> str:
    """A fingerprint of everything results/ is made from: the code and strategies of commit ``code``, and
    the data vault's folder data/ (without a vault: today's date, since every run then downloads the data).
    Not the vault's commit: a change to its notes or code is no reason to run."""
    parts = [f"{name}={git('rev-parse', f'{code}:{name}', root=root)}" for name in CODE]
    data = git("rev-parse", "HEAD:data", root=vault) if vault is not None and (vault / ".git").exists() else str(date.today())
    return hashlib.sha256("\n".join([*parts, f"data={data}"]).encode()).hexdigest()


def published(root: Path = ROOT) -> dict:
    """The state.json of what is on ``live`` now ({} if nothing is)."""
    git("fetch", "--depth", "1", "origin", BRANCH, root=root, check=False)
    text = git("show", f"FETCH_HEAD:{STATE}", root=root, check=False)
    try:
        return json.loads(text)
    except ValueError:
        return {}


def push(vault: Path | None, complete: bool, root: Path = ROOT, code: str = "HEAD") -> dict:
    """Replace ``live`` with one commit: this checkout's site/ and the results/ on disk, which were
    made with commit ``code`` (main may have moved on since)."""
    now = datetime.now(timezone.utc)
    before = published(root)
    state = {"inputs": inputs(vault, root, code) if complete else "incomplete", "published": f"{now:%Y-%m-%dT%H:%M:%SZ}",
             "complete": f"{now:%Y-%m-%d}" if complete else before.get("complete", f"{now:%Y-%m-%d}")}
    (root / STATE).write_text(json.dumps(state, indent=1) + "\n", encoding="utf-8", newline="\n")
    with tempfile.TemporaryDirectory() as tmp:           # an index of its own: the checkout's stays as it is
        env = {"GIT_INDEX_FILE": str(Path(tmp) / "index")}
        git("add", "--", "site", ".gitignore", root=root, env=env)
        git("add", "--force", "--", "results", root=root, env=env)
        tree = git("write-tree", root=root, env=env)
    who = {f"GIT_{role}_{k}": v for role in ("AUTHOR", "COMMITTER") for k, v in
           (("NAME", "github-actions[bot]"), ("EMAIL", "41898282+github-actions[bot]@users.noreply.github.com"))}
    commit = git("commit-tree", tree, "-m", f"site {now:%Y-%m-%d %H:%M} UTC", root=root, env=who)
    git("push", "--force", "origin", f"{commit}:refs/heads/{BRANCH}", root=root)
    return state


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", choices=["plan", "push", "fetch"])
    ap.add_argument("--vault", type=Path, default=ROOT.parent / "backpapers-data", help="the data vault's folder")
    ap.add_argument("--partial", action="store_true", help="some strategies are missing: try again next time")
    ap.add_argument("--code", default="HEAD", help="push: the commit the results were made with")
    args = ap.parse_args(argv)
    if args.what == "fetch":
        git("fetch", "--depth", "1", "origin", BRANCH)
        git("restore", "--source=FETCH_HEAD", "--worktree", "--", "results")
        print(f"results/ is as published {published().get('published')}")
        return 0
    if args.what == "plan":
        go = published().get("inputs") != inputs(args.vault)
        print("something is new: running" if go else "nothing is new since the last run")
        if os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
                fh.write(f"go={str(go).lower()}\n")
        return 0
    state = push(args.vault, complete=not args.partial, code=args.code)
    print(f"published on '{BRANCH}': {state}")
    if (date.today() - date.fromisoformat(state["complete"])).days >= MAX_DAYS_INCOMPLETE:
        print(f"::error::strategies have been missing from the results since {state['complete']}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
