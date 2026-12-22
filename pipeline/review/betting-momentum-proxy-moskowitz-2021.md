# Cross-Sectional Momentum Proxy for Betting-Market Momentum (`betting-momentum-proxy-moskowitz-2021`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Asset Pricing and Sports Betting (Tobias J. Moskowitz, 2021). https://doi.org/10.1111/jofi.13082
- Found by: openalex (`doi:10.1111/jofi.13082`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Sports betting contracts cannot be traded with free price data. The abstract says the paper's insight also predicts momentum and value in US equities, so I test cross-sectional momentum on point-in-time S&P 500 stocks as a loose proxy, which is implementable from daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 252-session and 21-session offsets relative to the decision date's close. Drop stocks with NaN prices at either offset. Weights: +1/N_long for the top quintile and -1/N_short for the bottom quintile.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review betting-momentum-proxy-moskowitz-2021 --match yes` (or `--match no --note "..."`)
