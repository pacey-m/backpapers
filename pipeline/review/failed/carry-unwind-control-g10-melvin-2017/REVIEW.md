# G10 Currency Carry with Stress and Value Controls on Unwinds (`carry-unwind-control-g10-melvin-2017`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: When Carry Goes Bad: The Magnitude, Causes, and Duration of Currency Carry Unwinds (Michael T. Melvin, Duncan D. Shand, 2017). https://doi.org/10.2469/faj.v73.n1.4
- Found by: openalex (`doi:10.2469/faj.v73.n1.4`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a G10 currency carry trade whose exposure is cut using the expected carry return, a financial stress indicator and a deviation from fundamental value. All of these can be approximated with G10 pairs, their interest-rate differences, VIX and a PPP-like long-term reversal proxy built from prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's rate-difference values. The sign for each currency vs USD: pair base currency has carry = +rate diff; pair quote currency (JPY, CHF, CAD, NOK, SEK) has carry = -rate diff, and a long currency position means a short pair position. If the trailing histories are too short at the first decisions, apply no scaling for that control. Percentiles use only past data.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-unwind-control-g10-melvin-2017 --match yes` (or `--match no --note "..."`)
