# Tactical Switch Between S&P 500 and 10-Year Treasuries Using the Relative Total Return CAPE (`rtrc-tactical-switch-pelaez-2021`)

- Outcome: **not_replicable** on 2026-12-20 (AI-generated, unverified)
- Paper: Tactical Asset Allocation with the Relative Total Return CAPE (Rolando F. Peláez, 2021). https://doi.org/10.3905/jpm.2021.1.206
- Found by: openalex (`doi:10.3905/jpm.2021.1.206`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The RTRC is a CAPE-type valuation ratio that needs ten years of inflation-adjusted S&P 500 earnings and total-return data, which Yahoo daily prices cannot supply. The engine's roughly 700-session window also cannot hold the long history needed to approximate it from prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rtrc-tactical-switch-pelaez-2021 --match yes` (or `--match no --note "..."`)
