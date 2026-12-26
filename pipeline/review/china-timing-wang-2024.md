# Faber 10-Month Moving-Average Timing on China A-Shares (`china-timing-wang-2024`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: How Meb Faber Timing Model Inspired Improving Portfolio Construction in China (K. Philip Wang, 2024). https://doi.org/10.54254/2754-1169/72/20240658
- Found by: openalex (`doi:10.54254/2754-1169/72/20240658`); text used: abstract only (open-access PDF unreadable or too short)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes applying Faber's moving-average timing model to China's capital market, which can be tested with daily prices of a US-listed China A-share ETF. Only the abstract is available, so the details follow Faber's standard 10-month rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes from the daily history by taking the last available close of each calendar month up to and including the decision date (the decision date is the month's last session). Use the last 10 of these. Return {ASHR: 1.0} or {ASHR: 0.0} on every monthly call.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review china-timing-wang-2024 --match yes` (or `--match no --note "..."`)
