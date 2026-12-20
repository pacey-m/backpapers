# Time-Series Factor Momentum on ETF Factor Spreads (`factor-momentum-everywhere-gupta-2019`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Factor Momentum Everywhere (Tarun Gupta, Bryan Kelly, 2019). https://doi.org/10.3905/jpm.2019.45.3.013
- Found by: openalex (`doi:10.3905/jpm.2019.45.3.013`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The core idea is time-series momentum applied to equity factor returns. It can be approximated with long-short spreads between style and factor ETFs, using daily prices only. The full text is unavailable, so this is implemented from the abstract and standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.84, annual return: None, annual vol: None
- Where: Abstract: the time-series factor momentum portfolio combining all 65 factors reports an annual Sharpe of 0.84. This differs from our five-ETF proxy.

## Notes from extraction to coding
Use 252-session total return from adjusted closes at each month-end decision. Signal ties (exactly 0) count as -1. Net the per-ticker weights across the five factors; the sum of absolute weights must not exceed 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review factor-momentum-everywhere-gupta-2019 --match yes` (or `--match no --note "..."`)
