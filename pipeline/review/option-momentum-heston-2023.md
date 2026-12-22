# Option Momentum on Equity Straddles (`option-momentum-heston-2023`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Option Momentum (Steven L. Heston, CHRISTOPHER S. JONES, Mehdi Khorram, Shuaiqi Li, Haitao Mo, 2023). https://doi.org/10.1111/jofi.13279
- Found by: openalex (`doi:10.1111/jofi.13279`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is each stock's past at-the-money straddle return, which needs individual-equity option prices. Free daily Yahoo closes cannot supply these, and no price-only proxy captures option returns.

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
      `python -m pipeline review option-momentum-heston-2023 --match yes` (or `--match no --note "..."`)
