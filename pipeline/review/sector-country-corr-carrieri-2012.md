# Sector versus Country Rotation on Relative Correlations (`sector-country-corr-carrieri-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Dynamics of Geographic versus Sectoral Diversification: Is There a Link to the Real Economy? (Francesca Carrieri, Vihang R. Errunza, Sergei Sarkissian, 2012). https://doi.org/10.1142/s201013921250019x
- Found by: openalex (`doi:10.1142/s201013921250019x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract's idea, that the relative correlation of countries versus industries with the US market shows which diversification dimension is gaining, can be computed from daily ETF prices. The trading rule itself is our own derivation, so confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-ends are the last session of each calendar month in the history passed in; the current date counts as the first of the 12. Each D needs 252 daily returns, so about 485 sessions of prices are needed in total. If any ETF lacks a full 252-return window at any of the 12 month-ends, return all-zero weights. SPY must be in the universe with weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sector-country-corr-carrieri-2012 --match yes` (or `--match no --note "..."`)
