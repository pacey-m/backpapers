# Stock Underperformance After Bond Rating Downgrades (`ratingdowngrade-dichev-2001`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: The Long‐Run Stock Returns Following Bond Ratings Changes (Ilia D. Dichev, Joseph D. Piotroski, 2001). https://doi.org/10.1111/0022-1082.00322
- Found by: openalex (`doi:10.1111/0022-1082.00322`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/0022-1082.00322)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is a Moody's bond rating downgrade of an individual firm, and no free daily price series records or reasonably approximates rating changes.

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
      `python -m pipeline review ratingdowngrade-dichev-2001 --match yes` (or `--match no --note "..."`)
