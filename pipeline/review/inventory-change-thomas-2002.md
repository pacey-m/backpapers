# Inventory Changes and Future Stock Returns (`inventory-change-thomas-2002`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Inventory Changes and Future Returns (Jacob K. Thomas, Huai Zhang, 2002). https://doi.org/10.1023/a:1020221918065
- Found by: openalex (`doi:10.1023/a:1020221918065`); text used: abstract only (open-access PDF: GET https://link.springer.com/content/pdf/10.1023/A:1020221918065.pdf failed: HTTP Error 503: Backend is unhealthy)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy sorts individual stocks on the annual change in balance-sheet inventory, which is accounting data. No free daily price series can supply or approximate it.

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
      `python -m pipeline review inventory-change-thomas-2002 --match yes` (or `--match no --note "..."`)
