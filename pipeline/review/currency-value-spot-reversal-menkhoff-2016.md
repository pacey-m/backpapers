# Currency Value: Long-Horizon Spot Reversal Rank Portfolio (G10) (`currency-value-spot-reversal-menkhoff-2016`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Currency Value (Lukas Menkhoff, Lucio Sarno, Maik Schmeling, Andreas Schrimpf, 2016). https://doi.org/10.1093/rfs/hhw067
- Found by: openalex (`doi:10.1093/rfs/hhw067`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/14851/13/FXVALUE_Rev3_cepr.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core idea, long cheap and short expensive currencies in a rank-weighted cross-section, can be approximated with G10 spot rates. CPI and fundamentals are unavailable, so the signal is the past nominal depreciation, which the paper shows is the stronger leg of its real-exchange-rate change signal.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.75, annual return: 0.0587, annual vol: 0.0781
- Where: Table 8 Panel B, rank portfolio on the negative 5-year nominal spot change (-Δ5y s), 1976-2014, quarterly. The paper's headline fundamentals-adjusted rank value portfolio has Sharpe about 0.8-0.9 (Table 5).

## Notes from extraction to coding
Need 650 weekdays of history (under the ~700 limit). Skip the rebalance if any pair lacks enough history. Sign flip for USD_xxx pairs is essential. Weights: demeaned ranks divided by the sum of their absolute values.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review currency-value-spot-reversal-menkhoff-2016 --match yes` (or `--match no --note "..."`)
