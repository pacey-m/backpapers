# Low Share Turnover Premium (`share-turnover-datar-1998`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Liquidity and stock returns: An alternative test (Vinay T. Datar, Narayan Y. Naik, Robert C. Radcliffe, 1998). https://doi.org/10.1016/s1386-4181(97)00004-9
- Found by: openalex (`doi:10.1016/s1386-4181(97)00004-9`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is share turnover (shares traded divided by shares outstanding). Daily data has no volume or share counts, and the intraday option has volume but no share counts and cannot use the point-in-time S&P 500 universe.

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
      `python -m pipeline review share-turnover-datar-1998 --match yes` (or `--match no --note "..."`)
