# Drift After Large News-Like Moves in High-Uncertainty Stocks (`news-drift-lee-2014`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Did Regulation Fair Disclosure, SOX, and Other Analyst Regulations Reduce Security Mispricing? (Edward Lee, Norman Charles Strong, Zhenmei Zhu, 2014). https://doi.org/10.1111/1475-679x.12051
- Found by: openalex (`doi:10.1111/1475-679x.12051`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper studies short-term price continuation after earnings announcements and analyst revisions, especially in high-uncertainty firms. Those event dates are not available, but large abnormal daily price moves can stand in for them, giving a testable, though loose, long-short drift strategy on S&P 500 stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns without forward-filling over missing prices. The cross-sectional mean uses the members passed on the decision date. With about 274 sessions of history required, return all-zero weights if fewer sessions are available. If two days tie for the largest absolute abnormal return, take the most recent. A zero or NaN standard deviation makes the stock ineligible. The top third is floor(n/3) stocks.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review news-drift-lee-2014 --match yes` (or `--match no --note "..."`)
