# Hurst-Filtered Bollinger Mean Reversion of Stocks Hedged Against the S&P 500 (HBB) (`hurst-bollinger-spread-balemarthy-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Hurst-Filtered Mean Reversion in Stock-Index Spreads: The HBB Model (Pragnyatejas Balemarthy, 2026). https://doi.org/10.5281/zenodo.24166559
- Found by: openalex (`doi:10.5281/zenodo.24166559`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The HBB signal (rolling hedge ratio to the S&P 500, Bollinger z-score of the spread, Hurst filter below 0.5) can be computed from prices alone. It is tested on daily closes of point-in-time S&P 500 members hedged with SPY. The paper itself is an untested hypothesis and only the abstract is available, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log prices throughout. Track open positions in state (entry date, side, beta at entry); the engine provides entry dates, but the side and beta must be stored by the strategy. Recompute z each day with the current 60-session beta to test exits, but size the SPY hedge with the beta at entry. Count holding sessions on the trading calendar. For the Hurst regression, skip the stock if any lag variance is zero or not finite. The first decisions happen once 121 sessions of history exist; before that, return all-zero weights. Return weights for open stocks plus SPY. Members with missing data inside their 121-session window are ineligible for new entries. Close their existing positions only if today's price is missing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hurst-bollinger-spread-balemarthy-2026 --match yes` (or `--match no --note "..."`)
