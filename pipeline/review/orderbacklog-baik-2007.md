# Change in Order Backlog (`orderbacklog-baik-2007`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Changes in Order Backlog and Future Returns (Bok Baik, Tae Sik Ahn, 2007). https://doi.org/10.35152/snusjb.2007.13.2.005
- Found by: openalex (`doi:10.35152/snusjb.2007.13.2.005`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy ranks firms on the year-over-year change in their reported order backlog, an accounting disclosure that cannot be derived or proxied from prices. It is a tradable strategy, so it is listed for reference.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.137, annual vol: None
- Where: Abstract: return of the hedge portfolio (long highest decile, short lowest decile of order backlog change) in the year after formation.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review orderbacklog-baik-2007 --match yes` (or `--match no --note "..."`)
