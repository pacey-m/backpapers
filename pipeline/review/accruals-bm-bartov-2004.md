# Value Investing Filtered by Accruals (`accruals-bm-bartov-2004`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Risk, Mispricing, and Value Investing (Eli Bartov, Myungsun Kim, 2004). https://doi.org/10.1023/b:requ.0000049321.34133.95
- Found by: openalex (`doi:10.1023/b:requ.0000049321.34133.95`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal needs each company's book equity and accounting accruals. Daily prices cannot supply or reasonably approximate them, and a price-based or value-ETF substitute would test a different idea.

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
      `python -m pipeline review accruals-bm-bartov-2004 --match yes` (or `--match no --note "..."`)
