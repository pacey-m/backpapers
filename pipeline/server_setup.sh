#!/usr/bin/env bash
# Runs the Backpapers AI pipeline on a Linux server (Oracle Cloud Always Free, Ubuntu 24.04, ARM or
# x86) instead of a home computer. See pipeline/README.md, "Running on a server".
#
#   bash server_setup.sh                    install everything, clone, log in, test (safe to re-run)
#   bash server_setup.sh --schedule         start the runs: `python -m pipeline cycle` every hour (cron)
#   bash server_setup.sh --schedule --backlog 20   ...plus up to 20 backlog papers per run
#   bash server_setup.sh --unschedule       stop the runs
#
# The first run creates a GitHub deploy key and stops until it is added to the repo (with write access).
# Secrets: the Claude token is kept in ~/.config/backpapers/secrets.env, the Alpaca keys in the clone's
# .env (both readable only by you). Never schedule this while another computer runs the pipeline.
set -euo pipefail

REPO="${BACKPAPERS_REPO:-pacey-m/backpapers}"
DIR="$HOME/backpapers"
KEY="$HOME/.ssh/backpapers_deploy"
SECRETS="$HOME/.config/backpapers/secrets.env"
RUNNER="$HOME/backpapers-run.sh"
export PATH="$HOME/.local/bin:$PATH"

schedule=0; unschedule=0; backlog=0
while [ $# -gt 0 ]; do
  case "$1" in
    --schedule) schedule=1 ;;
    --unschedule) unschedule=1 ;;
    --backlog) backlog="$2"; shift ;;
    *) echo "unknown option: $1"; exit 2 ;;
  esac
  shift
done

if [ "$unschedule" = 1 ]; then
  (crontab -l 2>/dev/null | grep -v backpapers-run.sh || true) | crontab -
  echo "stopped: no scheduled runs (a run in progress finishes on its own)"
  exit 0
fi

if [ "$schedule" = 1 ]; then
  [ -x "$RUNNER" ] || { echo "run 'bash server_setup.sh' (without --schedule) first"; exit 1; }
  extra=""; [ "$backlog" != 0 ] && extra=" --backlog $backlog"
  (crontab -l 2>/dev/null | grep -v backpapers-run.sh || true; echo "17 * * * * $RUNNER$extra") | crontab -
  echo "scheduled: every hour at :17 (UTC)$([ "$backlog" != 0 ] && echo ", new papers then up to $backlog backlog papers" || echo ", new papers only")"
  echo "only one run at a time; a run lasts until the queue is empty or Claude's usage limit is reached"
  echo "logs: $DIR/logs/pipeline-<date>.log"
  exit 0
fi

echo "== 1/7 system packages"
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq git curl ca-certificates build-essential cron >/dev/null
if ! command -v node >/dev/null || [ "$(node -p 'process.versions.node.split(".")[0]')" -lt 24 ]; then
  curl -fsSL https://deb.nodesource.com/setup_24.x | sudo -E bash - >/dev/null
  sudo apt-get install -y -qq nodejs >/dev/null
fi
echo "node $(node --version)"

echo "== 2/7 uv (Python) and Claude Code"
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null
command -v claude >/dev/null || curl -fsSL https://claude.ai/install.sh | bash >/dev/null
claude --version

echo "== 3/7 GitHub deploy key"
mkdir -p "$HOME/.ssh"; chmod 700 "$HOME/.ssh"
[ -f "$KEY" ] || ssh-keygen -q -t ed25519 -N "" -C "backpapers-server" -f "$KEY"
if ! grep -q backpapers_deploy "$HOME/.ssh/config" 2>/dev/null; then
  printf 'Host github.com\n  IdentityFile %s\n  IdentitiesOnly yes\n' "$KEY" >> "$HOME/.ssh/config"
  chmod 600 "$HOME/.ssh/config"
fi
ssh-keyscan -t ed25519 github.com 2>/dev/null >> "$HOME/.ssh/known_hosts"
sort -u -o "$HOME/.ssh/known_hosts" "$HOME/.ssh/known_hosts"
if ! git ls-remote "git@github.com:$REPO.git" >/dev/null 2>&1; then
  echo
  echo "GitHub does not accept this server yet. In the repo on github.com:"
  echo "  Settings -> Deploy keys -> Add deploy key, title 'oracle server', tick 'Allow write access', paste:"
  echo
  cat "$KEY.pub"
  echo
  echo "then run 'bash server_setup.sh' again."
  exit 1
fi

echo "== 4/7 clone"
if [ ! -d "$DIR/.git" ]; then
  git clone -q "git@github.com:$REPO.git" "$DIR"
fi
git -C "$DIR" config user.name "backpapers-server"
git -C "$DIR" config user.email "backpapers-server@users.noreply.github.com"
mkdir -p "$DIR/logs"

echo "== 5/7 Python environment"
[ -x "$DIR/.venv/bin/python" ] || uv venv -q --seed --python 3.14 "$DIR/.venv"
uv pip install -q --python "$DIR/.venv/bin/python" -r "$DIR/requirements.txt"

echo "== 6/7 secrets"
mkdir -p "$(dirname "$SECRETS")"; chmod 700 "$(dirname "$SECRETS")"
if [ ! -s "$SECRETS" ]; then
  echo "Claude token: on your PC run  .\\.venv\\Scripts\\python -m pipeline setup-token  and paste the token."
  read -rsp "CLAUDE_CODE_OAUTH_TOKEN: " tok; echo
  read -rsp "OPENALEX_API_KEY (optional, Enter to skip): " oa; echo
  (umask 077; echo "CLAUDE_CODE_OAUTH_TOKEN=$tok" > "$SECRETS")
  if [ -n "$oa" ]; then echo "OPENALEX_API_KEY=$oa" >> "$SECRETS"; fi
fi
chmod 600 "$SECRETS"
if [ ! -s "$DIR/.env" ]; then
  echo "Alpaca paper-trading keys (the same as in your PC's .env; Enter to skip):"
  read -rsp "APCA_API_KEY_ID: " k; echo
  read -rsp "APCA_API_SECRET_KEY: " s; echo
  if [ -n "$k" ] && [ -n "$s" ]; then
    (umask 077; printf 'APCA_API_KEY_ID=%s\nAPCA_API_SECRET_KEY=%s\n' "$k" "$s" > "$DIR/.env")
  fi
fi

echo "== 7/7 runner and check"
cat > "$RUNNER" <<EOF
#!/usr/bin/env bash
# Started by cron (server_setup.sh --schedule). One run at a time (the pipeline holds a lock).
export PATH="\$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"
cd "$DIR"
set -a; . "$SECRETS"; set +a
find logs -name 'pipeline-*.log' -mtime +60 -delete 2>/dev/null || true
exec .venv/bin/python -m pipeline cycle "\$@" >> logs/cron.log 2>&1
EOF
chmod 700 "$RUNNER"
(cd "$DIR" && set -a && . "$SECRETS" && set +a && .venv/bin/python -m pipeline doctor --live)
echo
echo "Set up. Test one paper:   $RUNNER --limit 1 ; tail -n 30 $DIR/logs/pipeline-\$(date +%F).log"
echo "Then start the schedule:  bash server_setup.sh --schedule"
