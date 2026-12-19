# Channel Breakout Long-Short on Major Cryptocurrencies (`channel-breakout-crypto-hudson-2019`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Technical trading and cryptocurrencies (Robert S. Hudson, Andrew Urquhart, 2019). https://doi.org/10.1007/s10479-019-03357-1
- Found by: openalex (`doi:10.1007/s10479-019-03357-1`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s10479-019-03357-1.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's channel-breakout family (one of five classes of technical trading rules) can be computed from daily crypto closes, and the paper's own out-of-sample note says it fades for Bitcoin, which makes it worth re-testing after 2018. Parameters are chosen from the paper's grid.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use closes only. Compute the signal for day t and t-1 using each day's own preceding 25-day window, so about 27 days of history are needed. Persist each coin's state across days (the engine's no-change option or recomputation by scanning history). If a coin has too little history, treat it as flat. Weights are fixed at +/-0.25.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review channel-breakout-crypto-hudson-2019 --match yes` (or `--match no --note "..."`)
