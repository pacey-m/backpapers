# Drift after Dividend Initiations and Omissions (`dividend-initiation-omission-michaely-1995`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Price Reactions to Dividend Initiations and Omissions: Overreaction or Drift? (Roni Michaely, Richard H. Thaler, Kent L. Womack, 1995). https://doi.org/10.3386/w4778
- Found by: openalex (`doi:10.3386/w4778`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w4778)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is a company starting or stopping its cash dividend. The engine supplies only adjusted closing prices, with no dividend history or announcements, so these events cannot be identified.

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
      `python -m pipeline review dividend-initiation-omission-michaely-1995 --match yes` (or `--match no --note "..."`)
