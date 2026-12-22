# Idiosyncratic Volatility Conditioned on Mispricing (Arbitrage Asymmetry) (`ivol-mispricing-asymmetry-stambaugh-2015`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Arbitrage Asymmetry and the Idiosyncratic Volatility Puzzle (Robert F. Stambaugh, Jianfeng Yu, Yu Yuan, 2015). https://doi.org/10.1111/jofi.12286
- Found by: openalex (`doi:10.1111/jofi.12286`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. The idea (IVOL has opposite signs among overpriced and underpriced stocks) can be approximated with S&P 500 daily prices, using a price-only mispricing composite in place of the paper's 11 anomalies.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with NaN in the lookback window. Weights are zero if fewer than 50 stocks remain. The MAX window and the reversal window both end on the decision date. Momentum uses the price at t-21 divided by the price at t-252, minus 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ivol-mispricing-asymmetry-stambaugh-2015 --match yes` (or `--match no --note "..."`)
