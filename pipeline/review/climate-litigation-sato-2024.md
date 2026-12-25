# Shorting Firms Hit by Climate Lawsuits (`climate-litigation-sato-2024`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Impacts of climate litigation on firm value (Misato Sato, Glen Gostlow, Catherine Higham, Joana Setzer, Frank Venmans, 2024). https://doi.org/10.1038/s41893-024-01455-y
- Found by: openalex (`doi:10.1038/s41893-024-01455-y`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The tradable idea, shorting a company after a climate lawsuit is filed or goes against it, depends entirely on a dated database of court cases and rulings. No free daily price series carries or approximates that information.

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
      `python -m pipeline review climate-litigation-sato-2024 --match yes` (or `--match no --note "..."`)
