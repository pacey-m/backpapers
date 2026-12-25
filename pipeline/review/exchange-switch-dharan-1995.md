# Post-Listing Drift after Exchange Switches (`exchange-switch-dharan-1995`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: The Long-Run Negative Drift of Post-Listing Stock Returns (Bala Ganga Dharan, David L. Ikenberry, 1995). https://doi.org/10.1111/j.1540-6261.1995.tb05188.x
- Found by: openalex (`doi:10.2307/2329326`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is the date on which a company moves its shares to the NYSE or AMEX from another market. No free daily price series records historical exchange switches, and prices give no reasonable proxy for them.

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
      `python -m pipeline review exchange-switch-dharan-1995 --match yes` (or `--match no --note "..."`)
