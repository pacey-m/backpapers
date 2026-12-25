# Commodities Only After Inflation Surprises (`inflation-surprise-commodities-brown-2025`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Optimal Use of Commodities across Different Portfolios (Rob Brown, 2025). https://doi.org/10.3905/jbis.2025.1.090
- Found by: openalex (`doi:10.3905/jbis.2025.1.090`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a tradable timing rule: hold commodities only when a backward-looking inflation surprise is above a set level. CPI is not available, but a market-based proxy (TIPS against nominal Treasuries) lets the idea be tested with daily ETF prices, as a loose replication.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes from the daily history by taking the last available row of each calendar month; the decision date is itself the current month-end. Require 28 month-end values for both TIP and IEF with no missing data, otherwise return all zeros. If more history is available, use only the latest 27 monthly differences: the last 3 for R and the 24 before them for the mean. The comparison is strict (S > 0.005). Return the target weight every month (1.0 or 0 for DBC).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review inflation-surprise-commodities-brown-2025 --match yes` (or `--match no --note "..."`)
