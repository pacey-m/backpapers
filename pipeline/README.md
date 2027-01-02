# Milestone 2: AI paper ingestion

The pipeline finds new papers, has Claude turn each one into a `strategies/<id>/` folder (`meta.json` + `strategy.py`, or a `not_replicable` `meta.json` on its own), checks the result with the same validation gate `run.py` uses, and publishes it. It adds strategies, and rewrites the ones that were once written from an abstract alone when the paper's full text turns up. Backtesting the library, the live records and the website's data are the daily run's job (`daily.yml`), so a slow or failed one never holds up the other.

## Quick start (Windows PowerShell, from the repo root)

```
.\.venv\Scripts\python -m pipeline doctor           # check the setup (Claude program, pypdf, npm, queue)
.\.venv\Scripts\python -m pipeline doctor --live    # ...and send one tiny test message to Claude
.\.venv\Scripts\python -m pipeline process --limit 1   # process the best paper in the queue
.\.venv\Scripts\python -m pipeline status           # funnel: how many papers reached each stage
```

Other commands:

```
python -m pipeline discover               # daily: newest arXiv q-fin papers + recent OpenAlex works (no AI)
python -m pipeline discover --backfill    # once: most-cited OpenAlex works since 2010 (no AI)
python -m pipeline discover --dry-run     # fetch and filter, write nothing
python -m pipeline classics               # once: queue the pre-2010 classics in pipeline/classics.csv (processed LAST)
python -m pipeline add 2401.01234         # queue one paper by arXiv id ...
python -m pipeline add 10.3905/jwm.2007.674809   # ... or by DOI (bypasses the keyword filter)
python -m pipeline texts                  # look for free full texts in the open catalogues (no AI)
python -m pipeline process [--limit N] [--key KEY] [--commit] [--model M] [--allow-abstract]
python -m pipeline process --backlog --limit 30   # bulk scan: older papers too
python -m pipeline cycle [--backlog N] [--max-minutes M]   # the scheduled run: pull, discover, every new paper (+ N backlog), push
python -m pipeline review <id> --match yes|no [--note "..."]   # record your check of an AI strategy
python -m pipeline setup-token            # make the CLAUDE_CODE_OAUTH_TOKEN secret for GitHub Actions
```

`process` uses the [Claude Code](https://code.claude.com/docs/en/setup) command-line program, logged in with your Claude subscription. It finds `claude` on the PATH or, if that fails, the copy bundled with the Claude Code extension for VS Code. Run `claude` once to log in if `doctor --live` says you are not logged in.

## The schedule (GitHub Actions)

The repo is public, so GitHub Actions minutes are unlimited and the scheduled pipeline runs there: `.github/workflows/pipeline.yml` starts `python -m pipeline cycle --max-minutes 270 --backlog <BACKLOG_PER_RUN>` once a day (08:23 UTC). No computer needs to stay on. GitHub runs one at a time; a run lasts until the queue is empty, Claude's usage limit is hit, or the 270-minute budget is used (no paper starts after it), and the next run carries on: the next day's, or after a usage limit the one that `resume.yml` starts as soon as the limit is over (`pipeline/resume.py`). Missing full texts are looked for by `texts.yml`, four times a day, next to it (`python -m pipeline texts --push`).

Each cycle (`pipeline/cycle.py`):
1. `git pull` (on a computer it first tidies up after an interrupted run);
2. discovers new papers (arXiv every run, paging back `settings.DISCOVER_DAYS` = 35 days; OpenAlex and SSRN (titles and abstracts from Crossref, never scraped) once a day), then looks for a free full text of every paper that lacks one (at most an hour per look);
3. processes every new paper (see point 5 below) in batches of 10 (`settings.DAILY_LIMIT`), committing and pushing after each batch, so an interrupted run loses at most the papers in hand; the daily run is started for the new strategies at most every 90 minutes;
4. then up to `--backlog N` older papers, beginning with the library's strategies that were written from an abstract and whose full text has been found, still taking newly found papers first.

- **Backlog per run:** repository variable `BACKLOG_PER_RUN` (Settings → Secrets and variables → Actions → Variables), default 100, which means as many as fit. `0` = new papers only.
- **Run now:** Actions → pipeline → Run workflow (the boxes override the backlog and limit for that run).
- **Pause:** Actions → pipeline → "..." → Disable workflow.
- **Logs:** each run's "Cycle" step. Each paper's time is in `runs.jsonl` (`seconds`).
- The runs use the `CLAUDE_CODE_OAUTH_TOKEN` secret, so the same Claude subscription and usage limit as your own chats. With the backlog on, the pipeline uses whatever is left in each usage window; set `BACKLOG_PER_RUN` lower (or 0) to keep more for yourself.
- A Claude error that is not the paper's fault (usage limit, login) never counts toward a paper's 3 allowed errors (`process.counts_as_error`), so hourly runs during a usage-limit window drop nothing.
- **When a run fails** (GitHub emails you): if Claude refused every call for a reason other than the usage limit, the login has most likely expired (the token from `setup-token` lasts a year). Run `python -m pipeline setup-token` on your computer and paste the new token into the `CLAUDE_CODE_OAUTH_TOKEN` secret.

## Running on your computer (the hosting switch)

Not in use: everything runs on GitHub (`pipeline/host.txt` says `github`). To move the scheduled work to this computer, for example to make the repo private, run from the repo root:

```
.\.venv\Scripts\python -m pipeline host pc        # move to this PC (GitHub's automatic runs turn off)
.\.venv\Scripts\python -m pipeline host github    # move back (the Windows tasks are removed)
.\.venv\Scripts\python -m pipeline host           # show where it runs now
```

`host pc` writes `pipeline/host.txt`, comments out the automatic triggers of the pipeline, daily and ci workflows (so a private repo spends no Actions minutes; Run workflow by hand still works), commits and pushes, then runs `local_setup.ps1 -EveryHours 1 -Backlog 100 -MaxMinutes 50 -Daily`. Runs on the wrong host do nothing, so the work never happens in two places. The PC must be on and logged in; a missed run starts when it is back.

`local_setup.ps1` can also be run by itself (without the switch it is your job to turn GitHub's schedule off):

```
powershell -ExecutionPolicy Bypass -File pipeline\local_setup.ps1               # new papers only
powershell -ExecutionPolicy Bypass -File pipeline\local_setup.ps1 -Backlog 10   # ...plus up to 10 backlog papers per run
```

It clones the repo into `%USERPROFILE%\backpapers-pipeline` (outside OneDrive; the runs never touch the folder you work in, and nobody should edit the clone by hand), makes its `.venv`, copies `.env`, and registers the Task Scheduler task **Backpapers pipeline**: `python -m pipeline cycle` every 4 hours (01:00, 05:00, ... local time) in a hidden window, while you are logged in. A run missed while the computer was off or asleep starts as soon as it is back. Run the script again to change `-EveryHours` or `-Backlog`. It also clones the private data vault next to the clone and copies `data\cache` and `data\runs-cache`, if there are any. With `-Daily` it registers **Backpapers daily**: `python -m pipeline daily` (pull, `track.py`, commit `ledger/`, publish the results on the branch `live`) on weekdays at 22:30 UTC, waiting for a running cycle to finish first.

The cycle is the same as above. Only one cycle runs at a time on the computer. Logs: `%USERPROFILE%\backpapers-pipeline\logs\pipeline-<date>.log`.

```
Start-ScheduledTask "Backpapers pipeline"            # run now
Get-ScheduledTaskInfo "Backpapers pipeline"          # last and next run; LastTaskResult 0 = fine
Disable-ScheduledTask "Backpapers pipeline"          # pause (Enable-ScheduledTask to resume)
cd ~\backpapers-pipeline; .\.venv\Scripts\python -m pipeline cycle --backlog 50   # one bulk run by hand
```

The runs use this computer's Claude Code login: the same subscription, and the same usage limit, as your own chats with Claude. Bulk backlog runs are best left to the night.

## Running on a server (Oracle Cloud Always Free, fallback)

Not in use (the schedule runs on GitHub). For a private repo, where GitHub's free minutes are too few. `pipeline/server_setup.sh` sets up an Ubuntu server (an Oracle Cloud *Always Free* `VM.Standard.A1.Flex` instance is enough: free forever, 4 ARM cores, 24 GB):

```
scp pipeline/server_setup.sh ubuntu@<server>:~      # from the repo folder on your computer
ssh ubuntu@<server>
bash server_setup.sh            # installs git, Node 24, uv + Python 3.14, Claude Code; makes a deploy key
                                # first time: add the printed key under GitHub -> Settings -> Deploy keys
                                # (tick "Allow write access"), then run it again: clone, venv, secrets, check
~/backpapers-run.sh --limit 1   # one test paper
bash server_setup.sh --schedule [--backlog N]   # cron: `python -m pipeline cycle` every hour at :17 UTC
bash server_setup.sh --unschedule
```

The Claude token (`python -m pipeline setup-token` on your computer) is kept in `~/.config/backpapers/secrets.env`, the Alpaca keys in `~/backpapers/.env`, both readable only by the server's user. Logs: `~/backpapers/logs/`. Runs are hourly because a run ends when the queue is empty or Claude's usage limit is hit; the next run starts within the hour. **Only one place may run the pipeline**: disable the GitHub workflow (and the Windows task) before `--schedule` on the server.

## Flow

```
discover (no AI) ──► queue/candidates.jsonl ──► fetch open full text (in memory)
                                                    │
                                    extract (Claude) ──► meta.json draft ──► schema + ticker-history checks
                                                    │                         (up to 2 repair rounds)
                      reject ◄──────────────────────┤
          not_replicable: meta.json only ◄──────────┤ replicate
                                                    ▼
                                      code (Claude) ──► pipeline/staging/<id>/strategy.py
                                                    │
                engine.validate (child process) ◄───┘  (up to 3 repair rounds, failed check details fed back)
                                                    │
                    pass ──► copy to strategies/<id>/ ──► gate: run.py --only <id> (exit 0) + meta/strategy tests
                                                    │
                                 gate passes ──► commit and push strategies/, queue and review notes
                fail at code or gate ──► pipeline/review/failed/<id>/ (status "failed" + status_reason), kept for review
```

The next daily run backtests each new strategy, registers it in `ledger/registry.json` and starts its live record. The pipeline never writes `ledger/` or `results/`; it starts the daily run after a push that brought new strategies, so they don't wait for the next scheduled one (`cycle.start_tracking`).

## Files

| Path | What it is |
|---|---|
| `pipeline/__main__.py` | the command line above |
| `pipeline/settings.py` | every pipeline setting (model, limits, sources, timeouts). Engine settings stay in `engine/config.py`. |
| `pipeline/discover.py` | stage 1: arXiv + OpenAlex, dedupe, keyword filter, replicability guess, ranking |
| `pipeline/texts.py` | finds a free, legal copy of each paper: arXiv, every free location in OpenAlex, Semantic Scholar, working papers under the same title, the open archives of universities (through CORE, 100 free questions a day), Internet Archive; in the scheduled run also a web search by Claude (Haiku, `prompts/find.md`, at most 150 papers a run) for papers none of these knows: it names links, the program opens and checks them; `queue/texts.jsonl` keeps the link, never the text |
| `pipeline/fulltext.py` | a downloaded page or PDF -> the text Claude reads, without references and proofs |
| `pipeline/llm.py` | calls `claude -p` (no tools, empty working folder, prompt on stdin) and reads its answers |
| `pipeline/extract.py` | stage 2: paper -> `meta.json` draft, forced fields, schema and ticker checks, repairs |
| `pipeline/coder.py` | stage 3: `meta.json` -> `strategy.py`, validation in a child process, repairs |
| `pipeline/process.py` | stages 2-4 for a batch: gate, review notes, failed folders, commit |
| `pipeline/metrics.py` | the funnel printed by `status` |
| `pipeline/prompts/extract.md`, `code.md` | the instructions Claude gets (the paper and the draft are added by the code) |
| `pipeline/queue/seen.jsonl` | every paper discover looked at, kept or not (dedupe memory). Committed. |
| `pipeline/queue/candidates.jsonl` | the work queue: papers that passed the filter, with a `priority`. Committed. |
| `pipeline/queue/runs.jsonl` | one record per processing attempt: outcome, stage, repairs used. Committed. |
| `pipeline/queue/human_reviews.jsonl` | your verdicts from `python -m pipeline review`. Committed. |
| `pipeline/queue/papers.csv` | readable register (opens in Excel): every paper processed or in the library, with title, authors, year, venue, link, outcome and strategy id. Rebuilt after each run from the files above; do not edit. A paper is never processed twice: discovery drops any paper whose DOI, arXiv id or title matches one already seen, and processing skips finished keys. |
| `pipeline/review/<id>.md` | review note and checklist for every strategy the pipeline added |
| `pipeline/review/failed/<id>/` | a failed attempt: meta.json (status `failed`), the last strategy.py, validation.json, REVIEW.md |
| `pipeline/staging/` | work folder for the candidate in progress (gitignored, emptied after each one) |

All queue files are append-only JSON Lines. To retry a paper, run `process --key <key>`: the newest record in `runs.jsonl` counts.

## Stages

1. **Discover** (no AI, so it uses no Claude quota)
   - arXiv API: categories `q-fin.PM`, `q-fin.TR`, `q-fin.ST`, `q-fin.CP`, `q-fin.GN`, newest 200 submissions.
   - OpenAlex API (free, no key needed): works in the Finance subfield (journals and SSRN-indexed working papers) found by a dozen title-and-abstract searches (`settings.OPENALEX_QUERIES`). Used for metadata only; **SSRN is never scraped or fetched**. Without a key, OpenAlex gives each IP address a small shared daily budget (about 100 requests); a daily run uses about 12, the backfill about 24. A free key (`OPENALEX_API_KEY`) raises that.
   - Dedupe against `strategies/*/meta.json`, `seen.jsonl` and `candidates.jsonl` by DOI, arXiv id (arXiv DOIs included) and normalised title.
   - Cheap filter on title + abstract: keep papers that mention a tradable rule (strategy, portfolio, anomaly, predict, momentum, carry, timing, allocation...), drop pure theory and option-pricing maths.
   - Replicability guess: `likely_free` (ETFs, indices, futures, FX, bonds, macro...), `likely_not_free` (CRSP/Compustat, single stocks, intraday, text, options data...), else `unknown`. All three are queued (`settings.QUEUE_NOT_FREE`, `PROCESS_REPLICABILITY`): some `likely_not_free` strategies can be copied after all. `discover --requeue-skipped` queues papers that an earlier setting held back (it fetches them again, since `seen.jsonl` keeps no abstracts).
   - Ranking (`priority`): likely_free first, then unknown, then likely_not_free; within those, trading-rule words in the title, keyword and free-data hits, open full text and citations; papers built on ML training pipelines (deep learning, LLMs, reinforcement learning...) are ranked down because the engine only allows deterministic numpy/pandas code.
2. **Extract** (Claude, `prompts/extract.md`)
   - **Only copies** (owner, 2027-01-01): the strategy must be one the authors state and test, on their own kind of market. Minor open details get the most standard choice, and every difference goes into `replication.deviations`. `replication.confidence` is a gate: `high` and `medium` are built, `low` is rejected. Needing data we lack is `not_replicable`.
   - **Patterns too** (owner, 2027-01-02): if the authors measure a pattern in returns but test no trade, the plainest trade on it is built, in the same queue. It is marked `replication.from_pattern`, always graded `low`, and its first deviation says that the trading rule is ours.
   - Input: the abstract and the full text, read in memory and never stored. A paper without a free full text waits (no Claude call) and is looked up again every `settings.TEXT_RETRY_DAYS` days; `process --key K --allow-abstract` sends one anyway.
   - Fidelity: the rules must be the authors' own. Claude gives a short quote for every rule, and a program checks that the words are in the paper (`extract.evidence_of`); what the paper leaves open is marked as our choice. The review note lists where each rule comes from.
   - Papers judged from their abstract before 2026-12-28 are read again once their text is found: a strategy is rewritten in place (new live version), and kept as it is if the rewrite fails or, graded `low` (outcome `loose`), if the paper allows no copy.
   - Entries written from a whole paper before 2027-01-01 are compared with it once (`audit.py`, `prompts/audit.md`): exact and close copies stay, others are written again if a better copy is possible, and otherwise stay as loose copies.
   - Claude answers `{decision, reason, meta, notes_for_coder, reported, other_strategies}` with decision `replicate`, `not_replicable` or `reject` (not a trading strategy: nothing is added).
   - **Several strategies in one paper**: `other_strategies` lists the paper's other distinct strategies (different signals, not parameter tweaks). Each is queued as its own candidate (`<key>#<name>`, up to `MAX_VARIANTS_PER_PAPER` = 3) and becomes its own library entry. Extra entries exist to add **uncorrelated** returns, so Claude lists only variants with a different signal, asset class or horizon, and rejects a variant that would be a near-copy of the main entry.
   - The code then forces what the AI must not decide: `origin: "ai-generated"`, `verified: false`, `paper.citation_verified: false`, `added`, and title, authors, DOI, arXiv id and URL from the discovery record. Ids that are taken get a `-2` suffix.
   - Checks: `schemas/meta.schema.json` (the same check as run.py), non-empty rules and instruments, and for an active strategy every ticker must have Yahoo prices and still trade. Claude is asked for tickers priced from `settings.TICKER_HISTORY_FROM` (2016-06-01), which give the full backtest from 2018. A younger one is accepted if it is priced at least `config.MIN_BACKTEST_YEARS` + `settings.LATE_START_WARMUP_YEARS` (3 + 1) years before today; the strategy then starts late (`engine/backtest.py: report_start`). Problems go back to Claude for up to 2 repairs.
3. **Code** (Claude, `prompts/code.md`)
   - Input: `engine/interface.py`, the validator rules (copied from `docs/ADDING_A_STRATEGY.md` section 3), the draft `meta.json` and two hand-written strategies as examples.
   - Output: `strategy.py` implementing `meta.rules` exactly, or `IMPOSSIBLE: <reason>`.
   - Validation: `python -m engine.validate pipeline/staging/<id> --json` in a child process with a timeout and without secrets in its environment. On failure, the failing check `detail` strings (not the `skipped` ones) go back to Claude for up to 3 repair rounds; after that the attempt is marked `failed`. Two validation timeouts in a row end the repairs early (each costs the full timeout, 15 minutes).
4. **Publish**
   - The folder is copied to `strategies/<id>/`. Gate: `python run.py --only <id>` (a dry run: exit 0 means validation passed, writes nothing) and `pytest tests/test_meta.py tests/test_strategies.py` must pass (the strategy tests for the new strategy only, `BACKPAPERS_TEST_ONLY=<id>`, so the gate stays fast as the library grows). On failure the folder is moved to `pipeline/review/failed/<id>/`.
   - With `--commit`: `git add strategies pipeline/queue pipeline/review` and commit. Never `ledger/` or `results/`.
5. **New papers vs backlog**: `process` and `cycle` take only new papers by default: published at most `settings.NEW_PAPERS_DAYS` (30) days before discovery first found it, or queued by hand with `add`. "New" is fixed when the paper is found, so it stays new until processed: a computer that was off, or a usage limit, delays a paper but never drops it (the window is a month because OpenAlex lists many journal papers weeks after their date). A paper that `failed` is tried once more `FAILED_RETRY_DAYS` (7) days later, so engine fixes made in between can let it through. Since discovery looks back 35 days, the computer can be off for about three weeks without missing a paper. The backlog (also the one-off `discover --backfill`, which seeded the queue with the most-cited OpenAlex works since 2010) is processed only on request: `cycle --backlog N`, `process --backlog`, or the workflow run by hand with "backlog" ticked. Every run stops cleanly at the subscription's usage limit; `process` also starts no new paper after `--max-minutes` (default 270, so a GitHub run ends before the job timeout).
6. **Intraday papers** (`rebalance` "I": US stocks and ETFs, BTC, ETH and LTC) run on the minute data in the vault. This run never downloads minute history: when the vault lacks a ticker, the paper is recorded as `deferred` with its draft and the tickers it `needs`, the vault's nightly `collect` run downloads them, and the next pipeline run goes on from the draft without reading the paper again. Tickers still missing after `DATA_WAIT_DAYS` (30) mean no free source has them, and the paper is rejected. Without the Alpaca keys (`APCA_API_KEY_ID` / `APCA_API_SECRET_KEY`) stock papers are `deferred` too. Coding, validation and the gate run in child processes without keys. Papers that need intraday **forex** prices are turned away: no free source has them complete. Daily crypto papers use Yahoo closes, daily forex papers the ECB reference rates and FRED interest rates (no keys).
7. **S&P 500 papers**: when the instruments contain `"SP500"` (a cross-sectional stock strategy on the index's point-in-time members), the parent process loads the membership and downloads the members' Alpaca daily closes (keys needed; the first download covers about 770 stocks). Without keys the paper is `deferred` like an intraday one. The vault has them already, so nothing is downloaded.

## Validating a candidate

The gate is `engine.validate.validate_folder(path)`. It takes a candidate folder, runs every check and returns the report `{"passed": bool, "checks": [{"name", "passed", "detail"}]}`. It never raises: an unreadable meta.json or strategy.py, or a market-data download error, becomes a failed check. Market data is downloaded (and cached) only when the static and interface checks pass. From a shell: `python -m engine.validate strategies/<id> [--json]` (exit code 0 if every check passed, else 1).

- A `not_replicable` meta.json gets a report with only `meta_schema`.
- A ticker that fails to download is dropped with a warning, and the strategy fails `data_coverage`.
- Checks that could not run because an earlier one failed have a detail starting with `skipped`. They are not fed back; fix the first failure.

## Where this differs from the original spec

- **Reported paper statistics are kept apart until checked.** The site treats `paper.reported` as checked (CLAUDE.md rule 6), so the figures the AI finds go into `paper.noted`, which the site shows marked as not checked, and into the review note (`pipeline/review/<id>.md`) with the table or page it cites. Copy them into `paper.reported` after checking them in the paper. `settings.ALLOW_AI_REPORTED_STATS = True` writes them straight to `meta.json`, prefixed "AI-extracted, not yet checked by a person".
- **Failed attempts stay out of `strategies/`.** The test suite (and so the daily job) imports every `strategy.py` in `strategies/`, so a failed attempt goes to `pipeline/review/failed/<id>/` with `status: "failed"` and the reason instead.
- **The publish gate also runs the tests** that the daily job runs, so a new strategy cannot break it.
- **Ticker history is checked before any code is written**, which saves a coding call when an ETF launched too late.
- **Volume over caution**: `likely_not_free` papers are processed, and a paper with several distinct strategies yields several entries (see Extract). Low-confidence tests are labelled as such on the site.
- **In sample vs out of sample is split at the paper's publication** (`paper.year`), so the extract step may move `paper.year` later than the discovery record (journal after preprint) but never earlier.

## Running Claude for free (personal use)

- Locally: the Claude Code CLI logged in with your Pro subscription. `pipeline/llm.py` runs `claude -p --output-format json --no-session-persistence --disallowedTools "*" --strict-mcp-config --max-turns 3 --system-prompt-file <file> --model <model>` with the prompt on stdin, in an empty temporary folder. No API key is needed.
- In CI: `.github/workflows/pipeline.yml` installs the CLI with npm and authenticates with the `CLAUDE_CODE_OAUTH_TOKEN` repo secret (generate it on your computer with `claude setup-token`). This uses your Pro subscription, which suits personal use. Switch to an API key if the site becomes a product.
- Models, one per step, none above Sonnet (owner, 2026-12-24): a first look at title and abstract drops papers that plainly hold no trading rule (`screen.py`, `claude-haiku-5-5`, medium effort, `BACKPAPERS_SCREEN_MODEL`); reading the paper into meta.json uses `claude-sonnet-5-6` at high effort (`BACKPAPERS_EXTRACT_MODEL`), and so does a second reading that compares the rules with the paper before any code is written (`check.py`; mistakes go back with the paper for a correction, whose rules the second reader then grades; what still misses a better copy is corrected once more, else listed as a loose copy); writing strategy.py uses `claude-sonnet-5-6` at high effort (`--model` / `BACKPAPERS_MODEL`). The full text is plain text with the reference list and proof-only appendices removed (`fulltext.py`).
- Throughput is capped by Pro usage limits: expect a few papers a day. A paper takes 1 to 3 extract calls, 1 to 3 checks and 1 to 4 code calls. When Claude reports an error (for example a usage limit), the batch stops and the paper stays queued (`errors (will be retried)` in `status`); after 3 errors that are the paper's own fault (a crash, or Claude timing out on it) a paper is skipped.

## Safety

- `validate.py` checks imports and calls with an AST scan, but **it is not a security sandbox**. Generated code is only imported by child processes (validation, gate, run.py) that get no secrets in their environment (`settings.SECRET_ENV_VARS`) and have timeouts. Still, run the pipeline in CI or a throwaway environment where you can; locally, it runs code an AI wrote on your computer.
- Claude itself runs with every tool disabled, so it can only answer in text: it cannot read files, run commands or browse.
- AI-generated strategies are always labelled "AI-generated" and "unverified" on the site until a person sets `verified: true` (CLAUDE.md rule 4). The review note has a checklist; record the verdict with `python -m pipeline review <id> --match yes|no`.

## Metrics to track

`python -m pipeline status` prints the share of candidates that reach each stage, the validation pass rate on the first attempt and after repairs, and how often a human review found that the code does not match the paper. If the success rate is low, improve the prompts in `pipeline/prompts/` (to pause: Actions → pipeline → Disable workflow).
