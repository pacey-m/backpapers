"""pipeline/host.py: switching the scheduled work between GitHub Actions and the PC."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from pipeline import host

ROOT = Path(__file__).resolve().parent.parent


def _copy_repo_bits(tmp: Path) -> Path:
    for rel in host.WORKFLOWS + [host.HOST_FILE]:
        (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / rel, tmp / rel)
    return tmp


def _active_lines(text: str) -> list[str]:
    """Lines between the host markers that are not commented out."""
    out, inside = [], False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith(host.START):
            inside = True
        elif s.startswith(host.END):
            inside = False
        elif inside and s and not s.startswith("#"):
            out.append(s)
    return out


def test_every_workflow_has_markers_and_the_switch_round_trips():
    for rel in host.WORKFLOWS:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert _active_lines(text), f"{rel}: automatic triggers must sit between the host markers"
        off = host.toggle_triggers(text, on=False)
        assert _active_lines(off) == []
        assert "workflow_dispatch" in off.split(host.END)[1]          # running by hand stays possible
        assert host.toggle_triggers(off, on=False) == off              # idempotent
        assert host.toggle_triggers(off, on=True) == text              # back exactly as it was


def test_the_repo_is_set_to_github_with_triggers_on():
    assert host.current(ROOT) == "github"
    for rel in host.WORKFLOWS:
        assert host.toggle_triggers((ROOT / rel).read_text(encoding="utf-8"), on=True) == \
            (ROOT / rel).read_text(encoding="utf-8")


def test_current_here_and_allowed(tmp_path, monkeypatch):
    assert host.current(tmp_path) == "github"                         # no file: github
    (tmp_path / "pipeline").mkdir()
    (tmp_path / host.HOST_FILE).write_text("PC  # comment\n", encoding="utf-8")
    assert host.current(tmp_path) == "pc"
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    assert host.here() == "github" and not host.allowed(tmp_path)
    monkeypatch.delenv("GITHUB_ACTIONS")
    assert host.here() == "pc" and host.allowed(tmp_path)


def test_switch_to_pc_and_back(tmp_path, monkeypatch):
    root = _copy_repo_bits(tmp_path)
    calls = []

    def fake(cmd, **kw):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(host.sys, "platform", "win32")
    assert host.switch("pc", root, fake, log=lambda m: None) == 0
    assert host.current(root) == "pc"
    for rel in host.WORKFLOWS:
        assert _active_lines((root / rel).read_text(encoding="utf-8")) == []
    git_cmds = [c[1:3] for c in calls if c[0] == "git"]
    assert git_cmds[0] == ["pull", "--rebase"] and ["push"] in [c[1:2] for c in calls if c[0] == "git"]
    setup = [c for c in calls if c[0] == "powershell"]
    assert setup and "local_setup.ps1" in " ".join(setup[0]) and "-Daily" in setup[0]

    calls.clear()
    assert host.switch("github", root, fake, log=lambda m: None) == 0
    assert host.current(root) == "github"
    for rel in host.WORKFLOWS:
        assert (root / rel).read_text(encoding="utf-8") == (ROOT / rel).read_text(encoding="utf-8").replace("\r\n", "\n")
    removal = [c for c in calls if c[0] == "powershell"]
    assert removal and "Unregister-ScheduledTask" in removal[0][-1]


def test_switch_rejects_unknown_host_and_stops_when_pull_fails(tmp_path):
    root = _copy_repo_bits(tmp_path)
    assert host.switch("server", root, lambda *a, **k: None, log=lambda m: None) == 2

    def failing(cmd, **kw):
        return subprocess.CompletedProcess(cmd, 1, "", "conflict")

    assert host.switch("pc", root, failing, log=lambda m: None) == 1
    assert host.current(root) == "github"                               # nothing changed


def test_daily_does_nothing_on_the_wrong_host_and_runs_track_on_the_pc(tmp_path, monkeypatch):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    (tmp_path / "pipeline").mkdir()
    (tmp_path / host.HOST_FILE).write_text("github\n", encoding="utf-8")
    calls = []

    def fake(cmd, **kw):
        calls.append(cmd)
        if cmd[:3] == ["git", "diff", "--cached"]:
            return subprocess.CompletedProcess(cmd, 1, "", "")        # there are changes
        return subprocess.CompletedProcess(cmd, 0, "", "")

    assert host.daily(tmp_path, fake, log=lambda m: None) == 0 and calls == []
    (tmp_path / host.HOST_FILE).write_text("pc\n", encoding="utf-8")
    assert host.daily(tmp_path, fake, log=lambda m: None) == 0
    assert any(c[-1] == "track.py" for c in calls)
    assert ["git", "push"] in calls and ["git", "add", "ledger"] in calls
    assert calls[-1][-2:] == ["engine.publish", "push"]              # the website's data, on its own branch


def test_track_py_does_nothing_on_github_while_the_pc_hosts(monkeypatch, capsys):
    import track
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setattr(host, "current", lambda root=host.ROOT: "pc")
    monkeypatch.setattr(track.loader, "discover", lambda: pytest.fail("track.py should not run"))
    assert track.main([]) == 0
    assert "hosting is set to 'pc'" in capsys.readouterr().out


def test_cycle_does_nothing_on_github_while_the_pc_hosts(monkeypatch, capsys):
    from pipeline import cycle
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setattr(host, "current", lambda root=host.ROOT: "pc")
    monkeypatch.setattr(cycle, "run", lambda *a, **k: pytest.fail("cycle should not run"))
    assert cycle.main(limit=None, backlog=0, do_push=False, model=None) == 0
    assert "hosting is set to 'pc'" in capsys.readouterr().out
