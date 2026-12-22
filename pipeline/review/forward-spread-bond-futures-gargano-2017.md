# Term-Structure (Roll-Yield) Forecast Timing of Treasury Futures (`forward-spread-bond-futures-gargano-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Bond Return Predictability: Economic Value and Links to the Macroeconomy (Antonio Gargano, Davide Pettenuzzo, Allan Timmermann, 2017). https://doi.org/10.1287/mnsc.2017.2829
- Found by: openalex (`doi:10.1287/mnsc.2017.2829`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. The core idea is to forecast Treasury excess returns from forward-curve information and trade bonds on the forecast. The universe is now futures-only, so the forecast comes from each Treasury future's own roll yield, a term-structure proxy for the forward spread.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only the four futures. Roll yield is read on the decision date, annualised, as a fraction (check units; convert percent to fraction if needed). If roll yield is missing or NaN for a future, set its weight to 0. Variance uses daily returns computed from the back-adjusted close ratios.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review forward-spread-bond-futures-gargano-2017 --match yes` (or `--match no --note "..."`)
