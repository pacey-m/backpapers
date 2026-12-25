# Asset Class Timing from Credit Spreads and the Gold Price (`market-signals-ranson-2016`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: Some Empirical Foundations for Tactical Asset Allocation (R. David Ranson, 2016). https://doi.org/10.3905/jwm.2016.19.3.062
- Found by: openalex (`doi:10.3905/jwm.2016.19.3.062`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The two signals (credit spreads and the gold price) can be proxied with daily ETF prices and turned into a monthly long-short rule across asset classes. Only the abstract is available, so the exact rule is our assumption.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes are the last available close of each calendar month, including the decision date. At least 13 month-end closes are needed for every signal ticker; return all zero weights until then. A ratio or growth of exactly 1 counts as widening or falling. Net the IEF weights from both sleeves. Gross exposure never exceeds 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review market-signals-ranson-2016 --match yes` (or `--match no --note "..."`)
