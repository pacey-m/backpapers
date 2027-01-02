# WTI Crude Futures: 14-Month Average Crossover or Momentum Extreme (`roc-or-ma-crude-gurrib-2024`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Trading Momentum in the U.S. Crude Oil Futures Market (Ikhlaas Gurrib, Olga Starkova, Dalia Hamdan, 2024). https://doi.org/10.32479/ijeep.16520
- Found by: openalex (`doi:10.32479/ijeep.16520#roc-14-or-14-month-moving-average-crossover`); text used: full text (https://econjournals.com/index.php/ijeep/article/download/16520/8218), read in memory, references and proofs removed (16,449 characters)
- One of several strategies in this paper: ROC-14 or 14-month moving-average crossover: Monthly long/short rule on WTI crude oil futures that trades when either signal fires: the price crossing above (buy) or below (sell) its 14-month moving average, or the 14-month rate of change crossing under -40% (buy) or over +40% (sell). Section 5.4, Figure 5.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a combined rule (14-month moving-average crossover or 14-month rate-of-change extreme) on monthly WTI futures prices, which CL=F can supply. Its moving-average crossovers add a trend signal that the library's rate-of-change-only entry does not have, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data); our own choice: Use of the back-adjusted CL=F series and execution at the next session's close.
- Rule 2: found in the paper (Section 6, Conclusive remarks)
- Rule 3: found in the paper (Section 5.4); our own choice: Simple average including the current month-end.
- Rule 4: found in the paper (Section 5.4); our own choice: Exact inequality form of the crossings.
- Rule 5: found in the paper (Section 5.4); our own choice: Treatment of conflicting or doubled signals within one month.
- Rule 6: found in the paper (Section 5.3); our own choice: Cash before the first signal.
- Rule 7: found in the paper (Section 5.3); our own choice: Unit size of 50% of NAV, cap of 4 units and monthly reset to target.

## Notes from extraction to coding
Build month-end closes by taking the last available daily close of each calendar month up to and including the decision date. Rebuild the state (direction, units) on every call by looping over months from the start of the history. The MA cross can first be evaluated at the 15th month-end (index 14), where SMA14 exists for both t and t-1. The ROC cross can first be evaluated at the 16th month-end (index 15). Evaluate each condition only when its inputs exist. In each month compute buy = ma_up or roc_buy and sell = ma_down or roc_sell. If both or neither are true, leave the state unchanged. If the signal matches the current direction, units = min(units + 1, 4); otherwise set the direction to the signal and units = 1. The target weight is direction * units * 0.5, which is 0 before the first signal. Only ratios of prices are used.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review roc-or-ma-crude-gurrib-2024 --match yes` (or `--match no --note "..."`)
