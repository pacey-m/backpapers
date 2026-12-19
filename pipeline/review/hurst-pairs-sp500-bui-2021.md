# Hurst Exponent Pair Trading on S&P 500 Stocks (`hurst-pairs-sp500-bui-2021`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Applying Hurst Exponent in pair trading strategies on Nasdaq 100 index (Quynh Bui, Robert Ślepaczuk, 2021). https://doi.org/10.1016/j.physa.2021.126784
- Found by: openalex (`doi:10.1016/j.physa.2021.126784`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S037843712100964X/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a stock pair-trading strategy that selects pairs by the Hurst exponent of the pair spread. The Nasdaq-100 universe is replaced by point-in-time S&P 500 members, and all unstated details are filled in with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with NaNs in the 252-session window. Compute correlations with numpy on the returns matrix and take the top 300 pairs from the upper triangle. Track entry dates per pair for the 60-session limit. Positions in the same stock from different pairs are excluded by the no-reuse rule. Do not trade at the first monthly formation until the z-score condition holds.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hurst-pairs-sp500-bui-2021 --match yes` (or `--match no --note "..."`)
