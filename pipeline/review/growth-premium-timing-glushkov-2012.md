# Timing the Revenue Growth Valuation Premium (`growth-premium-timing-glushkov-2012`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Importance of Catering Incentives for Growth Dynamics (Denys Glushkov, Katsiaryna Salavei Bardos, 2012). https://doi.org/10.1080/15427560.2012.734882
- Found by: openalex (`doi:10.1080/15427560.2012.734882`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a revenue-growth valuation premium built from firm-level sales growth and stock returns. That needs accounting (Compustat-type) data, which free daily prices cannot supply, even approximately. Only the abstract was available.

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
      `python -m pipeline review growth-premium-timing-glushkov-2012 --match yes` (or `--match no --note "..."`)
