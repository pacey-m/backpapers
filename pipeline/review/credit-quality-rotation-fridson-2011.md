# Tactical Rotation Between High-Yield and Investment-Grade Credit (`credit-quality-rotation-fridson-2011`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Tactical Allocation by Credit Quality (Martin S. Fridson, Camille Mcleod-Salmon, 2011). https://doi.org/10.3905/jpm.2011.38.1.069
- Found by: openalex (`doi:10.3905/jpm.2011.38.1.069`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes rotating between higher- and lower-rated corporate bonds according to the direction of credit risk premiums, which can be tested with bond ETFs. The paper gives no forecasting signal that we can see, so the trend signal is our own assumption and the test is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end closes as the last available close in each calendar month within the history passed in; the current decision date is the current month-end. At least two month-ends are needed, otherwise return zero weights. IEI must be in the universe with weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review credit-quality-rotation-fridson-2011 --match yes` (or `--match no --note "..."`)
