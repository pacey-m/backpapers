# Rolling AR(1) Forecast Trading Rule on International Real Estate ETFs (`ar1-reit-etf-timing-cabrera-2011`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Linear and Nonlinear Predictablity of International Securitized Real Estate Returns: A Reality Check (Juan Cabrera, Tao Wang, Jian Yang, 2011). https://doi.org/10.1080/10835547.2011.12091317
- Found by: openalex (`doi:10.1080/10835547.2011.12091317`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes short-horizon return forecasting and trading-rule profitability in international securitized real estate markets. A rolling AR(1) sign rule on real-estate ETFs is a faithful, testable proxy. This was implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns with pct_change on adjusted closes. Handle NaNs by dropping them per ticker. VNQI starts in 2010, so all three tickers have enough history. A daily rebalance will trade often; this is intended.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ar1-reit-etf-timing-cabrera-2011 --match yes` (or `--match no --note "..."`)
