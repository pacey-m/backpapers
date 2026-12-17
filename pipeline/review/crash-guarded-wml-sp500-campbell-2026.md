# Crash-Guarded Winners-Minus-Losers Momentum on S&P 500 Stocks (`crash-guarded-wml-sp500-campbell-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: The Changing Anatomy of Momentum Crashes: Over 150 Years of UK Evidence (Gareth Campbell, Minyou Fan, Jiadong Liu, Le Zheng, 2026). https://doi.org/10.2139/ssrn.7832319
- Found by: ssrn (`doi:10.2139/ssrn.7832319`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it concerns momentum crashes and rebound exposure. The standard 12-1 winners-minus-losers strategy on S&P 500 members, with a bear-market crash guard, can be tested from daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use positional offsets on the price window (t is the last row). Drop stocks with NaNs in the needed prices. Decile size is floor(N/10), at least 1. If the bear state holds, return all-zero weights. SPY weight must be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crash-guarded-wml-sp500-campbell-2026 --match yes` (or `--match no --note "..."`)
