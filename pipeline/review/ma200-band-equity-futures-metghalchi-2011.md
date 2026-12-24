# 200-Day MA Band Rule on US Equity Index Futures (`ma200-band-equity-futures-metghalchi-2011`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Are moving average trading rules profitable? Evidence from the European stock markets (Massoud Metghalchi, Juri Marcucci, Yung-Ho Chang, 2011). https://doi.org/10.1080/00036846.2010.543084
- Found by: openalex (`doi:10.1080/00036846.2010.543084#ma-rule-on-equity-index-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: MA rule on equity index futures: Long or flat on each of ES=F, NQ=F, YM=F and RTY=F, long when the close is above the 200-day SMA of returns-built prices. Daily rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's increasing moving-average rule can be applied directly to equity index futures with daily settlement prices. This is a different instrument set from the main European-ETF entry, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compounding returns to build the price series: start at 100 on the first available date and use cumprod(1+ret). Hold the state per instrument (long or flat) between signals. Require 200 observations before trading. RTY=F may have a shorter history; if so, trade only the instruments with enough data and keep weights at 25% each.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma200-band-equity-futures-metghalchi-2011 --match yes` (or `--match no --note "..."`)
