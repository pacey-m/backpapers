# Emerging-Market Country ETF Momentum (12-1, Long-Short) (`em-country-momentum-ding-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: Post-Publication Decay of Classic Asset-Pricing Factors: An Updated International Replication through 2026 (铭扬 丁, 2026). https://doi.org/10.5281/zenodo.24852975
- Found by: openalex (`doi:10.5281/zenodo.24852975#emerging-market-country-etf-momentum`); text used: abstract only (no open full text)
- One of several strategies in this paper: Emerging-market country ETF momentum: Each month-end, rank emerging-market country ETFs (e.g. EWZ, EWW, EWT, EWY, FXI, EZA, EWM, THD, ECH, TUR, EIDO, EPHE) by 12-1 month return, go long the top third and short the bottom third with equal weights. This is a proxy for the paper's strongest finding, the persistence of emerging-market WML.
- Model: claude-opus-5-5
- Decision: replicate. The paper's strongest finding is that emerging-market momentum (WML) persisted through 2016-2026. It can be tested approximately with a cross-sectional 12-1 momentum long-short on emerging-market country ETFs using free daily prices. This uses different instruments and a country-level signal, so it is distinct from the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end prices by taking the last available session in each calendar month from the daily history window, including the current decision date as the latest month-end. The signal for decision month-end m is P[m-1]/P[m-12] - 1, where index 0 is the current month-end, so at least 13 month-end observations are needed. If fewer than 3 ETFs have valid signals, return all-zero weights. Break ties in the ranking by ticker name alphabetically, so the results are deterministic. All tickers have history from before 2015, so the first decisions should already have the full universe.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review em-country-momentum-ding-2026 --match yes` (or `--match no --note "..."`)
