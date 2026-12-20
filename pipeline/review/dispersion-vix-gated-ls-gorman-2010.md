# Dispersion- and VIX-Gated Long-Short Stock Portfolio (`dispersion-vix-gated-ls-gorman-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: The Cross-Sectional Dispersion of Stock Returns, Alpha, and the Information Ratio (Larry R. Gorman, Steven G. Sapra, Robert A. Weigand, 2010). https://doi.org/10.3905/joi.2010.19.3.113
- Found by: openalex (`doi:10.3905/joi.2010.19.3.113`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says cross-sectional return dispersion and the VIX forecast how far apart high- and low-performing stock portfolios will be, so I turned that into a dispersion/VIX-gated long-short winners-minus-losers portfolio of S&P 500 stocks. Only the abstract was available, so every detail is an assumption and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the daily cross-sectional std with pandas std(axis=1) of pct_change over the current members' columns. Need at least 250+21 sessions of history; return cash until then. The VIX series must be aligned by date. Keep ^VIX weight at 0. If fewer than 50 valid stocks, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dispersion-vix-gated-ls-gorman-2010 --match yes` (or `--match no --note "..."`)
