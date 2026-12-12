# Variance-Managed Long-Only Top-20 Momentum (`vm-longonly-mom-top20-shah-2026`)

- Outcome: **published** on 2026-12-12 (AI-generated, unverified)
- Paper: A Simulation Gate Fails for Variance-Managed Long-Only Momentum on NSE Data (Mann Shah, 2026). https://doi.org/10.5281/zenodo.25047508
- Found by: openalex (`doi:10.5281/zenodo.25047508`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes an implementable price-only rule: a long-only top-20 momentum book scaled by the inverse of its own trailing volatility. Indian NSE stocks are unavailable, so we test the rule on point-in-time S&P 500 members and fill the unstated details with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip stocks with missing closes at t, t-21 or t-252. For the 126-session volatility, use the daily simple returns of the 20 selected stocks, averaged across stocks each day (ignore NaNs when averaging), then take the standard deviation with ddof=1. If fewer than 20 stocks are eligible, equal-weight those available, giving each 1/N. On the first decisions, a stock lacking 253 sessions of history is not eligible.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vm-longonly-mom-top20-shah-2026 --match yes` (or `--match no --note "..."`)
