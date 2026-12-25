# Broken IPOs: Shorting IPOs that Trade Below Offer (`broken-ipo-underperformance-boulton-2026`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Broken IPOs (Thomas Jason Boulton, 2026). https://doi.org/10.1108/rcf-09-2026-0117
- Found by: openalex (`doi:10.1108/rcf-09-2026-0117`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal depends on each IPO's offer price and on a database of U.S. IPOs, and Yahoo daily adjusted closes carry neither. Without them a stock cannot be classified as broken, and a tradable IPO-ETF proxy would not test the paper's idea.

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
      `python -m pipeline review broken-ipo-underperformance-boulton-2026 --match yes` (or `--match no --note "..."`)
