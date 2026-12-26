# Moving Backpapers off the PC

Written 2026-12-25 for the owner.

The project already runs in the cloud. GitHub collects the prices, reads the papers, runs the backtests and keeps the live records, and Cloudflare serves the website. With the PC switched off, all of that carries on. Only one thing still happens on the PC: the chats with Claude that change the code. Moving means having those chats at claude.ai/code instead of in VS Code.

## How to move

1. Go to [claude.ai/code](https://claude.ai/code) and connect GitHub. When GitHub asks which repositories the Claude app may use, choose `backpapers` and `backpapers-data`.
2. Start a session and add both repositories to it. Claude copies them fresh from GitHub every time and reads `CLAUDE.md` (the rules and past decisions) and `OWNER.md` in `backpapers-data` (how you like to work, and where things stand). Add both every time, and begin with "Read CLAUDE.md in backpapers first": in a session with two repositories Claude opens a guide only once it works in that folder.
3. For the first session, ask: "Run the tests, then push a small test note to main and remove it again." This shows that the setup works. Claude normally pushes to a branch of its own, so say "push to main" when you want a change to go live: the website and the daily runs only follow `main`.
4. Copy the keys in the `.env` file into a password manager. GitHub has its own copies, but it never shows them again.
5. The folder `backpapers-data\raw` (4.6 GB, the original Databento files) exists only on the PC. Everything the library uses from it is in `backpapers-data` on GitHub, and the owner decided not to keep a second copy (2026-12-25).
6. Work this way for a week or two. Then the project folders on the PC can go: `Backpapers`, `backpapers-data`, and an old copy called `backpapers-pipeline` in the user folder, which nothing uses.

Nothing on GitHub or Cloudflare has to change for this, and going back is one `git clone`.

To set up the weekly check, see [MAINTENANCE.md](MAINTENANCE.md#setting-up-the-weekly-check).

## Switching between VS Code and the cloud

Chats don't travel, only what is saved on GitHub. So it is the same two steps in both directions:

1. Before you leave, in either place: "Finish up, push everything to main in both repos, and update the notes in OWNER.md."
2. Where you arrive, in a new chat. VS Code: "Get the latest version of both repos, then read CLAUDE.md and OWNER.md." Cloud, with both repositories added: "Read CLAUDE.md in backpapers first, then OWNER.md in backpapers-data."

Don't let both work on the project at the same time.

## What you gain

- You can work from any computer or phone, and a session goes on after you close the tab.
- There is one copy of everything. The PC's copy of the data was already days behind GitHub's.
- Nothing depends on OneDrive, which can disturb a code folder while it syncs it.

## What you give up

- **Claude remembers only what is written down.** Its memory on the PC does not come along, so its content was moved to `OWNER.md` and `CLAUDE.md`. Old chats stay on the PC. If you agree on something important, ask Claude to write it down.
- **Slower starts.** Each session copies the repositories (about 1 GB with the data) and installs Python again, which takes a few minutes.
- **A smaller machine.** It has about 4 processors, 16 GB of memory and 30 GB of disk. That is enough for the tests and for single strategies. Rerunning the whole library belongs on GitHub's ten machines, as it does now.
- **Limited internet.** By default a cloud session reaches GitHub and the Python packages, but not Yahoo, Alpaca and the other price sources. It rarely needs them, because the prices are in `backpapers-data`. If it ever does, add their addresses in the environment's network settings.
- **No local preview.** You see a website change once Cloudflare has published it, or in a screenshot from Claude.
- **The private data goes to one more place.** A session that includes `backpapers-data` puts the bought futures prices on a temporary Anthropic machine. Leave that repository out when a task does not need prices.

It costs nothing extra. Cloud sessions use the same Claude allowance as chats on the PC, and so does the paper pipeline.

## What still needs a person

- **Around 1 December 2027:** the Claude login the pipeline uses lasts one year. Renew it with `python -m pipeline setup-token` and put the result in the GitHub secret `CLAUDE_CODE_OAUTH_TOKEN` ([backpapers > Settings > Secrets and variables > Actions](https://github.com/pacey-m/backpapers/settings/secrets/actions), the pencil next to its name). Never put it in a file or a chat. The command opens a browser, so it needs a computer with Claude Code; `claude setup-token` does the same without this repository.
- **When GitHub emails about a failed run:** paste the email into a Claude session. The daily `health` run sends the same kind of email when something has quietly stopped.
