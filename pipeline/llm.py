"""Calling Claude through the headless Claude Code CLI (``claude -p``).

This uses the Claude subscription the CLI is logged in with (locally: run
``claude`` once and log in; in CI: the ``CLAUDE_CODE_OAUTH_TOKEN`` secret made
with ``claude setup-token``). No API key is needed.

Each call is a fresh, tool-less, single-purpose conversation (``web=True``, only for finding free copies
of papers in texts.py, leaves it the web search and nothing else):

* the prompt goes in on stdin (no command-line length limit),
* ``--system-prompt-file`` replaces Claude Code's own system prompt,
* ``--disallowedTools "*"`` removes every tool, so Claude can only answer in text,
* it runs in an empty temporary folder, so no project files, hooks or MCP
  servers are picked up, and ``--no-session-persistence`` keeps nothing.

Anything that calls Claude takes an ``LLM``: a callable ``(system, prompt) -> text``.
Tests pass a fake one.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Callable, Protocol

from pipeline import settings


class LLM(Protocol):
    def __call__(self, system: str, prompt: str) -> str: ...


class LLMError(RuntimeError):
    """Claude could not be called (CLI missing, not logged in, usage limit, timeout...).

    The batch stops on this error; the candidate stays in the queue for the next run.
    """


INSTALL_HINT = ("Install Claude Code (https://code.claude.com/docs/en/setup), run `claude` once and log in "
                "with your Claude account, or set CLAUDE_CODE_OAUTH_TOKEN (made with `claude setup-token`). "
                "The Claude Code extension for VS Code also works: it ships its own claude program, which "
                "is found automatically.")


def _version_key(path: Path) -> tuple[int, ...]:
    """(2, 1, 330) from '.../anthropic.claude-code-2.1.330-win32-x64/...'."""
    m = re.search(r"claude-code-(\d+(?:\.\d+)*)", str(path))
    return tuple(int(x) for x in m.group(1).split(".")) if m else (0,)


def find_claude(binary: str = settings.CLAUDE_BIN) -> str | None:
    """Path of the Claude Code CLI, or None.

    ``binary`` on PATH first; for the default name also the native installer's
    folders and the newest copy bundled with the VS Code extension.
    """
    found = shutil.which(binary)
    if found or binary != "claude":
        return found or (binary if Path(binary).is_file() else None)
    home = Path.home()
    exe = "claude.exe" if os.name == "nt" else "claude"
    for p in (home / ".local" / "bin" / exe, home / ".claude" / "local" / exe):
        if p.is_file():
            return str(p)
    bundled = []
    for editor in (".vscode", ".vscode-insiders", ".cursor", ".windsurf"):
        bundled += (home / editor / "extensions").glob(f"anthropic.claude-code-*/resources/native-binary/{exe}")
    return str(max(bundled, key=_version_key)) if bundled else None


class ClaudeCLI:
    """``LLM`` backed by ``claude -p --output-format json``."""

    def __init__(self, model: str | None = settings.MODEL, binary: str = settings.CLAUDE_BIN,
                 timeout: float = settings.CLAUDE_TIMEOUT_S, run: Callable = subprocess.run,
                 effort: str | None = None, web: bool = False) -> None:
        self.web = web
        self.model = model or None
        self.effort = effort
        self.on_call: Callable | None = None   # given each call's JSON result (pipeline/tokens.py)
        self.binary = binary
        self.timeout = timeout
        self._run = run
        self.calls = 0
        self.cost_usd = 0.0  # Claude Code's own estimate; on a subscription nothing is billed per call

    def command(self, system_file: Path) -> list[str]:
        """The argument list (without the prompt, which goes on stdin)."""
        exe = find_claude(self.binary) or self.binary
        cmd = [exe, "-p", "--output-format", "json", "--no-session-persistence",
               *(("--tools", "WebSearch", "--allowedTools", "WebSearch") if self.web else ("--disallowedTools", "*")),
               "--strict-mcp-config", "--max-turns", "8" if self.web else "3",
               "--system-prompt-file", str(system_file)]
        if self.model:
            cmd += ["--model", self.model]
        if self.effort:
            cmd += ["--effort", self.effort]
        return cmd

    def __call__(self, system: str, prompt: str) -> str:
        if self._run is subprocess.run and find_claude(self.binary) is None:
            raise LLMError(f"the Claude Code CLI ({self.binary!r}) was not found. {INSTALL_HINT}")
        with tempfile.TemporaryDirectory(prefix="backpapers-claude-") as tmp:
            sys_file = Path(tmp) / "system.md"
            sys_file.write_text(system, encoding="utf-8")
            work = Path(tmp) / "work"   # empty working directory: nothing to read or configure
            work.mkdir()
            try:
                proc = self._run(self.command(sys_file), input=prompt, capture_output=True, text=True,
                                 encoding="utf-8", errors="replace", cwd=str(work), timeout=self.timeout,
                                 env=_claude_env())
            except subprocess.TimeoutExpired as exc:
                if self.on_call:
                    self.on_call(None)
                raise LLMError(f"claude did not answer within {self.timeout:.0f} s") from exc
            except OSError as exc:
                raise LLMError(f"could not start claude: {exc}. {INSTALL_HINT}") from exc
        self.calls += 1
        return self._parse(proc.returncode, proc.stdout or "", proc.stderr or "")

    def _parse(self, code: int, stdout: str, stderr: str) -> str:
        data = None
        text = stdout.strip()
        for chunk in (text, text.splitlines()[-1] if text else ""):  # whole output, else its last line
            try:
                data = json.loads(chunk)
                break
            except json.JSONDecodeError:
                continue
        if self.on_call:
            self.on_call(data if isinstance(data, dict) else None)
        if not isinstance(data, dict):
            detail = (stderr or stdout).strip()[-800:]
            raise LLMError(f"claude exited with code {code} and no JSON result: {detail or '(no output)'}")
        self.cost_usd += float(data.get("total_cost_usd") or 0.0)
        result = data.get("result")
        if data.get("is_error") or code != 0 or not isinstance(result, str):
            msg = (result if isinstance(result, str) else "") or data.get("subtype") or stderr.strip()[-800:]
            hint = (" (if this model is not available on your plan, set BACKPAPERS_MODEL or pass --model, "
                    "e.g. --model sonnet)") if "model" in msg.lower() else ""
            raise LLMError(f"claude reported an error ({data.get('subtype', 'error')}): {msg[:800]}{hint}")
        return result


def _claude_env() -> dict[str, str]:
    """Environment for the claude child process: keep auth, drop tokens it does not need."""
    drop = set(settings.SECRET_ENV_VARS) - {"CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"}
    env = {k: v for k, v in os.environ.items() if k not in drop}
    # Claude Code caches each prompt for 1 hour, at twice the input price. The paper's text is never read
    # again, so use the 5-minute cache (1.25x): calls follow closely enough to reuse the system prompt.
    env["FORCE_PROMPT_CACHING_5M"] = "1"
    return env


# --------------------------------------------------------------------------- #
# reading answers
# --------------------------------------------------------------------------- #
_FENCE = re.compile(r"```[ \t]*([A-Za-z0-9_+-]*)[ \t]*\r?\n(.*?)\r?\n[ \t]*```", re.S)


def fenced_blocks(text: str, lang: str | None = None) -> list[str]:
    """Contents of ```lang fenced blocks (all blocks if ``lang`` is None)."""
    out = []
    for m in _FENCE.finditer(text or ""):
        if lang is None or m.group(1).lower() == lang.lower():
            out.append(m.group(2))
    return out


class ParseError(ValueError):
    """The answer did not contain what was asked for."""


def extract_json(text: str) -> dict:
    """The JSON object in the last ```json block, else in an untagged block, else the outermost {...}."""
    text = text or ""
    candidates = list(reversed(fenced_blocks(text, "json"))) + list(reversed(fenced_blocks(text, "")))
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        candidates.append(text[start:end + 1])
    error = ""
    for c in candidates:
        try:
            obj = json.loads(c)
        except json.JSONDecodeError as exc:
            error = str(exc)
            continue
        if isinstance(obj, dict):
            return obj
    raise ParseError("no valid JSON object found in the answer" + (f" ({error})" if error else ""))


def extract_python(text: str) -> str:
    """The Python source in the last ```python block (or the only fenced block)."""
    blocks = fenced_blocks(text, "python") or fenced_blocks(text, "py")
    if not blocks:
        blocks = fenced_blocks(text, "")
    if not blocks:
        raise ParseError("no ```python code block found in the answer")
    return blocks[-1].strip() + "\n"
