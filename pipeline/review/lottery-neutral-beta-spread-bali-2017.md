# Lottery-Neutralised Beta Spread (Low minus High Beta within MAX Groups) (`lottery-neutral-beta-spread-bali-2017`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: A Lottery-Demand-Based Explanation of the Beta Anomaly (Turan G. Bali, Stephen J. Brown, Scott Murray, Yi Tang, 2017). https://doi.org/10.1017/s0022109017000928
- Found by: openalex (`doi:10.1017/s0022109017000928`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a beta anomaly that disappears once beta-sorted portfolios are neutralised to lottery demand (MAX). That can be built from daily S&P 500 prices as a long-short beta spread within MAX groups.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the market return as the cross-sectional mean of member returns each day. Drop stocks with NaNs in the 252-day window beyond the 200-observation minimum. If a MAX quintile has fewer than 10 stocks, skip it and renormalise the remaining quintiles so total long is 1 and total short is -1. Use the last 21 sessions of the window for MAX.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lottery-neutral-beta-spread-bali-2017 --match yes` (or `--match no --note "..."`)
