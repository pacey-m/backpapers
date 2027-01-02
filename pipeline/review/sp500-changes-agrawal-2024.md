# Trading S&P 500 Additions and Removals with Machine-Learning Forecasts (`sp500-changes-agrawal-2024`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Hunting Tomorrow's Leaders: Using Machine Learning to Forecast S&P 500 Additions & Removal (Vidhi Agrawal, Eesha Khalid, Tianyu Tan, Doris Xu, 2024). https://arxiv.org/abs/2412.12539
- Found by: arxiv (`arxiv:2412.12539`); text used: full text (https://arxiv.org/pdf/2412.12539), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors propose buying S&P 500 additions and shorting removals, helped by a Random Forest forecast, and support it only with post-announcement price moves. We have no S&P announcement dates, and the forecast needs analyst coverage, audit data and accounts of companies outside the index.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sp500-changes-agrawal-2024 --match yes` (or `--match no --note "..."`)
