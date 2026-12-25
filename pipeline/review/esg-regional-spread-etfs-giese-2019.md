# Regional ESG ETF Minus Parent-Index ETF Spread (`esg-regional-spread-etfs-giese-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Performance and Risk Analysis of Index-Based ESG Portfolios (Guido Giese, Linda-Eling Lee, Dimitris Melas, Zoltán Nagy, Laura Nishikawa, 2019). https://doi.org/10.3905/jii.2019.9.4.046
- Found by: openalex (`doi:10.3905/jii.2019.9.4.046`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes regional and global ESG Leaders index portfolios against their parent indices, so we test it as a dollar-neutral spread of ESG ETFs against matching conventional ETFs for the US, developed ex-US and emerging markets.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Fixed weights each month-end. If an ETF has no price on a date (early history), hold nothing until all six have prices.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review esg-regional-spread-etfs-giese-2019 --match yes` (or `--match no --note "..."`)
