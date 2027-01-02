# Keeping Backpapers running

Three layers, each for a different kind of problem:

| Layer | Finds | Needs |
|---|---|---|
| Every workflow fails loudly | an expired login, a missing key, a crash | nothing: GitHub emails the owner |
| `health`, once a day (`engine/health.py`) | something that stopped, never started, or publishes old results | nothing: it fails, so GitHub emails the owner |
| The weekly check by Claude (below) | what still works but works badly | a scheduled task at claude.ai/code/routines |

The third layer exists because the worst problems so far were green: a paper that kept the pipeline busy for hours, a setting that made every daily run redo the whole library, a download that hung for 50 minutes, a test that turned good strategies away.

**When GitHub emails about a failed run**, start a Claude session on `backpapers` and `backpapers-data` and paste the email.

## Setting up the weekly check

1. Go to [claude.ai/code/routines](https://claude.ai/code/routines) and choose **New task**.
2. Name: `Backpapers weekly check`. Trigger: **Schedule**, and change **Daily** to **Weekly**. Repositories: `backpapers` and `backpapers-data`. Cloud environment: **Default**. Model: Sonnet. Connectors: none needed. "Auto-fix pull requests" makes no difference, because the check opens none.
3. Prompt: `Do the weekly check in docs/MAINTENANCE.md of the backpapers repository. Read CLAUDE.md there and OWNER.md in backpapers-data first. Most weeks nothing needs changing: then change nothing, and say so. If something is really broken, push the finished fix straight to main. End with a report of at most ten lines in plain words.`
4. Create it, press **Run now** once, and read the report to see that it can reach both repositories.

Each run's report is in the task's history. What needs the owner arrives through the watchdog's email.

## The weekly check

For the Claude session that does it. Read `CLAUDE.md` first, and `OWNER.md` in `backpapers-data`. **The normal result is no change at all.** The project is finished; this check looks for faults, not for improvements. If the list below is clean, say so in two lines and stop: no commits, no tidying, no tuning, no rewording, no new features, no new strategies. A fault is something that stopped, lost data or papers, gives a wrong result, or wastes hours. In a cloud session `gh` works for what GitHub's REST API offers (`gh api`, `gh run list`, `gh workflow run`), not for `gh pr` and `gh issue`.

1. **Runs of the last 7 days** in both repositories: any failure or cancellation, anything still running after 6 hours, and for each workflow the longest run against the usual one. Usual: `daily` 5 to 15 minutes (about 45 after a change to the engine), `collect` 2 to 20, `pipeline` 20 to 110 for 100 papers, `ci` 15, `health` 1. When a daily run is slow, compare its ten machines and then the steps of the slowest one.
2. **Is a new day cheap?** In the logs of a daily run after new prices, the lines `backtests: {...}` should show mostly `reused` and `extended`. Many reruns with the reason `engine` without a change to the engine, or `older data` for most strategies of one market, are a bug. S&P 500 strategies do rerun (about 320) when a member's old price was really corrected; every day is a bug.
3. **Papers** (`python -m pipeline status`, and the last week in `pipeline/queue/runs.jsonl`): crashes, the same reason for several failures, papers `deferred` for more than a week, no new papers found for 4 days. A stop at Claude's usage limit is normal; the next day's run carries on.
4. **Data:** `data/status.json` in `backpapers-data` is at the last completed day for each market (weekends and holidays count as closed). The month's spend in `data/futures/purchases.csv` is well under the $2 limit (normal: about $1). The repository is under 4 GB.
5. **Live records:** the newest rows in `ledger/` are at most a few days old, and no commit of the week removed one (`git log --since="8 days ago" --numstat -- "ledger/*.csv"`: the second column is 0).
6. **Website:** the Cloudflare check on the newest commit of `live` succeeded.

### What to fix and what to leave

Fix it, run the tests, push to `main`, and check the next real run: bugs in the pipeline, the workflows, the downloads, the website or the documentation, and runs that only need starting again.

Never on your own: the engine's rules, costs and metrics; ledger rows; anything that spends money or raises a limit; secrets; schedules and chaining; making a test or a check easier to pass; deleting data. If one of those is needed, write what was found, the options and a recommendation to `docs/NEEDS_OWNER.md` and push it. The daily watchdog then fails, so GitHub emails the owner every day until the file is gone. Delete it once the owner has decided. This repository is public: nothing private goes into it.

Record a lasting lesson where the next session will read it: a rule or decision in `CLAUDE.md`, something about the owner in `OWNER.md`.

## Problems seen before

| What it looked like | Cause |
|---|---|
| The pipeline runs for hours on one paper | A source that refuses requests. Papers no longer download minute history; the nightly collection does, for at most 10 minutes a run. |
| Every daily run reruns the whole library | `why: engine`: a setting printed in another order by each process (a `set`). `why: older data` for futures: compared by rounded returns. |
| 320 S&P 500 strategies rerun without a new day | One stock's history was rewritten for a rounding difference. The collection log says `corrected from <day>`; the tolerance is `store.SAME_RETURN`. |
| Some daily machines redo all their stock strategies without new data | Until 2027-01-02 the data key listed every index loaded on the machine, so its first strategy on the company accounts changed every key. A key covers only what its strategy reads. |
| Strategies fail the publish gate with a table of holdings | Until 2026-12-26 the test limited how far prices may carry positions to 240%. It is now the broker's own limit (`engine/margin.py`). |
| One daily machine takes 50 minutes, the others 2 | The checkout of `backpapers-data` hung. It now gets 4 minutes and a second try. |
| "The hosted runner lost communication" | Out of memory or disk. |
| Prices missing for a while | FRED, the ECB, Yahoo or Alpaca down for hours. The next collection catches up. |
| Scheduled runs hours late or missing | Normal on GitHub. Only days without a run matter. |
| Futures not bought | The key, or a quote above the limits (`vault/settings.py` in `backpapers-data`). |
| Claude refuses every call | The usage limit (normal), or the login that lasts until about 1 December 2027 (`python -m pipeline setup-token`). |
