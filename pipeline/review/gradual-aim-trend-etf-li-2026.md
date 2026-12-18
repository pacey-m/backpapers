# Gradual Trading Toward a Trend Aim Portfolio (multi-asset ETFs) (`gradual-aim-trend-etf-li-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Optimal Investment with Quadratic Transaction Costs in a Multifactor and Stochastic Interest Rate Environment (Lingfei Li, Qianyu Liu, Chen Yang, 2026). https://doi.org/10.1137/26m1889473
- Found by: openalex (`doi:10.1137/26m1889473`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mainly mathematical (PDEs and deep learning) and gives no concrete signals. Its practical core, trading gradually toward an aim portfolio under quadratic costs, can be tested as a partial-adjustment multi-asset trend portfolio on ETFs, though only as a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep the previous target weights as internal state (or read the current positions). The aim weight formula is sign(r)*0.10/(vol*sqrt(10)), capped at 0.30 in absolute value, then gross-scaled to at most 1.5. Skip assets with fewer than 252 sessions of history or zero vol (aim 0).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review gradual-aim-trend-etf-li-2026 --match yes` (or `--match no --note "..."`)
