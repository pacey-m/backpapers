# Time-Series Factor Momentum on Style ETF Spreads (`ts-factor-momentum-etf-pairs-ehsani-2022`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Factor Momentum and the Momentum Factor (Sina Ehsani, Juhani T. Linnainmaa, 2022). https://doi.org/10.1111/jofi.13131
- Found by: openalex (`doi:10.1111/jofi.13131`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's core idea, time-series factor momentum (go long factors with a positive past year and short those with a negative one), can be tested with long-short pairs of style and factor ETFs. It is implemented from the abstract only, with assumed details.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log returns over 252 sessions as the 12-month lookback. Cash is the remainder. Treat a zero spread return as short. Net the SPY weight across factors. If an ETF lacks history at a decision date, drop that factor for the date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ts-factor-momentum-etf-pairs-ehsani-2022 --match yes` (or `--match no --note "..."`)
