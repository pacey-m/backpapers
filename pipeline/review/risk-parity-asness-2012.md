# Levered Risk Parity Hedged with 60/40 (`risk-parity-asness-2012`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Leverage Aversion and Risk Parity (Clifford S. Asness, Andrea Frazzini, Lasse Heje Pedersen, 2012). https://doi.org/10.2469/faj.v68.n1.1
- Found by: openalex (`doi:10.2469/faj.v68.n1.1`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Risk parity only needs return volatilities of broad asset classes, which liquid futures provide. The abstract frames it against the market portfolio, so it is tested as levered risk parity hedged with a 60/40 stock/bond benchmark.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes come from the history passed in: group by calendar month and take the last value. Drop the first month of the window if it may be partial, which is harmless either way. A monthly return for a commodity needs both month-end closes; average across those available, skipping NaNs. The three series must be aligned on the same months before computing the covariance. A commodity with no current price gets weight 0 and is excluded from N. The 4x leverage cap is applied before subtracting the benchmark weights, and the gross cap of 2 after.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review risk-parity-asness-2012 --match yes` (or `--match no --note "..."`)
