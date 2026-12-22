# European Country ETF Momentum, Long-Short (`europe-country-momentum-ls-bauer-2010`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Conditional Asset Pricing and Stock Market Anomalies in Europe (Rob M. M. J. Bauer, Mathijs Cosemans, Peter C. Schotman, 2010). https://doi.org/10.1111/j.1468-036x.2008.00453.x
- Found by: openalex (`doi:10.1111/j.1468-036x.2008.00453.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its one clearly tradable anomaly is European momentum, which the three-factor model cannot explain. I implement it as a long-short 12-1 momentum rule on European country ETFs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes. Signal = close[t-21]/close[t-252]-1. If fewer than 6 ETFs have valid signals, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review europe-country-momentum-ls-bauer-2010 --match yes` (or `--match no --note "..."`)
