# Global Seasonality Factor Ensemble in Futures (`seasonality-ensemble-butler-2026`)

- Outcome: **not_replicable** on 2026-11-30 (AI-generated, unverified)
- Paper: Global Seasonality Factor Investing (Andrew Butler, Adam Butler, Maciej Zawadzki, 2026). https://arxiv.org/abs/2611.15657
- Found by: arxiv (`arxiv:2611.15657`); text used: arXiv HTML (https://arxiv.org/html/2611.15657)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's strategy is a tradable futures ensemble, but each market's seasonal curve needs at least 10 years of training data (the paper uses up to 70+ years), and the engine only sees about 700 sessions of history starting in 2015. Many of the 50 futures, such as Gilts, JGBs, Bunds, gasoil, palm oil, canola and robusta, also have no long-lived US ETF proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.62, annual return: None, annual vol: 0.2
- Where: Section 3.6, text discussing Figures 16-17: the seasonality ensemble (day-of-month, day-of-quarter, day-of-half-year and day-of-year models; day-of-week excluded) has a net out-of-sample Sharpe of 0.62 for Jan 1995 to Jun 2026, and 0.85 gross. annual_vol is the 20% volatility that Section 3 says all portfolio results are scaled to, not a separately reported realised figure.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review seasonality-ensemble-butler-2026 --match yes` (or `--match no --note "..."`)
