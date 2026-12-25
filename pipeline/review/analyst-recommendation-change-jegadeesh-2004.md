# Change in Consensus Analyst Recommendation (`analyst-recommendation-change-jegadeesh-2004`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Analyzing the Analysts: When Do Recommendations Add Value? (Narasimhan Jegadeesh, Joonghyuk Kim, Susan D. Krische, Charles M.C. Lee, 2004). https://doi.org/10.1111/j.1540-6261.2004.00657.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2004.00657.x`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/j.1540-6261.2004.00657.x)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The core signal is the change in (and level of) the consensus sell-side analyst recommendation, which needs a history of analyst ratings that free daily price data cannot provide or approximate.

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
      `python -m pipeline review analyst-recommendation-change-jegadeesh-2004 --match yes` (or `--match no --note "..."`)
