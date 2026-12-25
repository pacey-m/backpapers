# Macromomentum: Country Equity Index Momentum (`macromomentum-bhojraj-2006`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Macromomentum: Returns Predictability in International Equity Indices* (Sanjeev Bhojraj, Bhaskaran Swaminathan, 2006). https://doi.org/10.1086/497416
- Found by: openalex (`doi:10.1086/497416`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core signal, momentum across national stock indices, needs only daily prices, which liquid US-listed country ETFs provide. Only the abstract is available, so the portfolio construction details are standard assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end closes from the daily history (last available session of each calendar month, the current date being the latest month-end). Cohort k (k = 0..5) uses month-end t-k and month-end t-k-6, so up to 12 month-ends are needed. Eligibility is per cohort. Break ranking ties deterministically, for example by ticker order with a stable sort. Return weights for all universe tickers, with zero for unselected ones.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macromomentum-bhojraj-2006 --match yes` (or `--match no --note "..."`)
