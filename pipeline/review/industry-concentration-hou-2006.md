# Industry Concentration Premium (Competitive minus Concentrated Industries) (`industry-concentration-hou-2006`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Industry Concentration and Average Stock Returns (Kewei Hou, David T. Robinson, 2006). https://doi.org/10.1111/j.1540-6261.2006.00893.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2006.00893.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is a Herfindahl index of industry concentration built from firm sales, assets or book equity and industry classification codes. None of these can be derived, even approximately, from daily prices.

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
      `python -m pipeline review industry-concentration-hou-2006 --match yes` (or `--match no --note "..."`)
