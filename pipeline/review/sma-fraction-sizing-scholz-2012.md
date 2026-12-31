# Long-or-Cash SMA Timing with a 25% Fixed Fraction on Non-Equity Futures (`sma-fraction-sizing-scholz-2012`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Size matters! How position sizing determines risk and return of technical timing strategies (Peter Scholz, 2012). https://www.econstor.eu/bitstream/10419/55526/1/685609758.pdf
- Found by: openalex (`title:size matters how position sizing determines risk and return of technical timing strategies#non-equity-futures-5-day-sma-long-or-cash-with-25-fraction`); text used: full text (https://www.econstor.eu/bitstream/10419/55526/1/685609758.pdf), read in memory, references and proofs removed (6,800 characters)
- One of several strategies in this paper: Non-equity futures 5-day SMA long-or-cash with 25% fraction: Apply the same daily rule (long when the close is at or above the average of the previous 5 closes, otherwise cash, 25% of each market's equal budget) to Treasury, energy, metal, grain, livestock and currency futures: ZN=F, ZB=F, CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a daily simple-moving-average long-or-cash rule with fixed position fractions, and it can be applied unchanged to non-equity futures with daily settlement prices. The 5-day window and 25% fraction are the first window the paper lists and the fraction it finds best on risk-adjusted return.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.2075, annual return: 0.0101, annual vol: 0.0489
- Where: Table 4 (f-25%), p. 29, row drift 0.086, SMA 5; the same figures appear in Table 10, volatility 0.26. These are averages over simulated random-walk paths calibrated to stock indices, without costs, not results for these futures.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The whole rule: the 16 markets and equal capital budgets.
- Rule 2: found in the paper (Section III.2, p. 5); our own choice: Choice of d = 5 among the windows the paper lists.
- Rule 3: found in the paper (Section III.2, p. 5)
- Rule 4: found in the paper (Section III.3, p. 6); our own choice: Choice of the 25% fraction and the 1/16 market budget.
- Rule 5: found in the paper (Section III.3, p. 6); our own choice: Resetting all long positions when any market's signal changes.
- Rule 6: found in the paper (Section III.3, p. 6); our own choice: The expected share of days in cash is our estimate.

## Notes from extraction to coding
Use the last 6 available closes of each market: today's close p_t and the mean of the 5 before it; long if p_t >= mean. Prices are back-adjusted, and only this comparison is used. If a market has fewer than 6 valid closes, or no price today, treat a missing history as cash and a missing price today as keeping its previous signal. To detect a signal change statelessly, compare today's signal vector with the one computed for the previous session. On the first decision of the backtest (no positions held yet), return the full target weights even if no signal changed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sma-fraction-sizing-scholz-2012 --match yes` (or `--match no --note "..."`)
