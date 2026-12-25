# PEAD Concentrated in Stocks with Low Order-Flow Efficiency (`pead-orderflow-efficiency-chung-2011`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Market Efficiency and the Post-Earnings Announcement Drift* (Dennis Y. Chung, Karel Hrazdil, 2011). https://doi.org/10.1111/j.1911-3846.2011.01078.x
- Found by: openalex (`doi:10.1111/j.1911-3846.2011.01078.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal conditions post-earnings drift on short-horizon return predictability from signed order flow, and it ranks stocks by earnings surprise. That needs trade-and-quote data and earnings/analyst data, which free daily prices cannot supply. The library already holds price-jump proxies for earnings drift.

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
      `python -m pipeline review pead-orderflow-efficiency-chung-2011 --match yes` (or `--match no --note "..."`)
