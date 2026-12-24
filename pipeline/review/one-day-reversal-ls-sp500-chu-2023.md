# One-Day Cross-Sectional Reversal, S&P 500 Decile Long-Short (`one-day-reversal-ls-sp500-chu-2023`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Cross-sectional reversal of intraday returns and investor heterogeneity in an emerging market (Xiaojun Chu, Shuang Song, 2023). https://doi.org/10.1016/j.bir.2023.01.002
- Found by: openalex (`doi:10.1016/j.bir.2023.01.002#sp500-one-day-reversal-long-short`); text used: abstract only (no open full text)
- One of several strategies in this paper: SP500 one-day reversal long-short: Daily rebalance on S&P 500 point-in-time members: long the bottom decile and short the top decile of the previous session's close-to-close return, equal weights.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a cross-sectional reversal of short-horizon returns. A daily-horizon version on point-in-time S&P 500 members is testable with daily closes and sits at a different horizon from the weekly and monthly reversal entries already in the library.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only the last two closes per stock for the signal. If fewer than 20 stocks have valid returns, hold no positions. Round the decile size to the nearest integer, with a minimum of 1 per leg. Returned weights should sum to approximately 0 with gross 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review one-day-reversal-ls-sp500-chu-2023 --match yes` (or `--match no --note "..."`)
