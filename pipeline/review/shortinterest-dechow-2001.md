# Short Interest and Fundamental-to-Price Ratios (`shortinterest-dechow-2001`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Short-sellers, fundamental analysis, and stock returns (Patricia Dechow, Amy P. Hutton, Lisa K. Meulbroek, Richard G. Sloan, 2001). https://doi.org/10.1016/s0304-405x(01)00056-3
- Found by: openalex (`doi:10.1016/s0304-405x(01)00056-3`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy needs each stock's short interest (and accounting data for the fundamental-to-price ratios), and neither can be derived from daily prices. A price-only stand-in would test a different idea.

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
      `python -m pipeline review shortinterest-dechow-2001 --match yes` (or `--match no --note "..."`)
