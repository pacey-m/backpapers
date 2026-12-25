# Piotroski F-Score: Separating Winners from Losers among Value Stocks (`fscore-value-piotroski-2000`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Value Investing: The Use of Historical Financial Statement Information to Separate Winners from Losers (Joseph D. Piotroski, 2000). https://doi.org/10.2307/2672906
- Found by: openalex (`doi:10.2307/2672906`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal requires annual financial statement data (book equity and the nine F-score accounting items), which no free daily price series can provide. A price-only substitute would test a different idea, not this paper's.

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
      `python -m pipeline review fscore-value-piotroski-2000 --match yes` (or `--match no --note "..."`)
