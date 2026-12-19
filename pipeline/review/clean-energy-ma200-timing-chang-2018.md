# Clean Energy ETF 200-Day Moving Average Timing (`clean-energy-ma200-timing-chang-2018`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Moving Average Market Timing in European Energy Markets: Production Versus Emissions (Chia‐Lin Chang, Jukka Ilomäki, Hannu Laurila, Michael J. McAleer, 2018). https://doi.org/10.3390/en11123281
- Found by: openalex (`doi:10.3390/en11123281#clean-energy-etf-ma-timing`); text used: open-access PDF (https://www.mdpi.com/1996-1073/11/12/3281/pdf?version=1543131450), read in memory
- One of several strategies in this paper: Clean energy ETF MA timing: Hold ICLN (iShares Global Clean Energy) when its close is above its 200-day simple moving average, otherwise cash, checked daily. This proxies the paper's Stoxx 600 renewable energy result.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's renewable-energy result, a 200-day moving-average timing rule, can be tested on the liquid ICLN ETF with daily closes. It uses a different instrument and asset from the main carbon and energy-futures entry, and the rule takes the position out of the market a large part of the time.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return 'no change' is not needed; just output weight 1.0 or 0.0 daily. If fewer than 200 closes are available, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review clean-energy-ma200-timing-chang-2018 --match yes` (or `--match no --note "..."`)
