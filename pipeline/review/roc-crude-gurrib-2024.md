# 14-Month Rate-of-Change Extremes in WTI Crude Oil Futures (`roc-crude-gurrib-2024`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Trading Momentum in the U.S. Crude Oil Futures Market (Ikhlaas Gurrib, Olga Starkova, Dalia Hamdan, 2024). https://doi.org/10.32479/ijeep.16520
- Found by: openalex (`doi:10.32479/ijeep.16520`); text used: full text (https://econjournals.com/index.php/ijeep/article/download/16520/8218), read in memory, references and proofs removed (16,449 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a monthly long/short rule on WTI crude oil futures, based on the 14-month rate of change with +40%/−40% levels. The engine's CL futures can compute it directly.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data, p. 597); our own choice: Use of the back-adjusted front-contract series
- Rule 2: found in the paper (Section 6, Conclusive Remarks, p. 602)
- Rule 3: found in the paper (Section 5.4, p. 601); our own choice: Exact inequalities at the threshold
- Rule 4: found in the paper (Section 5.3, p. 600); our own choice: Size of one unit (100% of NAV notional)
- Rule 5: found in the paper (Section 5.3, p. 600); our own choice: Cap of two units (engine limit); cash before the first signal

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules ignore repeated same-direction signals and call this "our choice". Section 5.3 states that each repeat is its own trade, closed at the next opposite signal. Each repeat should add another unit (e.g. two buys give +200%); the opposite signal closes all units and opens one in the new direction. (the paper: "a return is calculated by offsetting a buy with the next")

## Notes from extraction to coding
Build month-end closes from the daily CL=F series (last non-missing close in each calendar month up to the decision date; the decision date is itself the month's last session). Use all history the function receives, and loop over the months from the first one with both ROC(t) and ROC(t-1) (16 month-ends are needed). Keep a signed unit count starting at 0. On a buy signal: if the count is <= 0 set it to +1, otherwise set it to min(count + 1, 2). On a sell signal: if the count is >= 0 set it to -1, otherwise set it to max(count - 1, -2). Return weight = count * 1.0 for CL=F. This lets signals from before 2018 set the opening position. A month in which ROC is already beyond a level without having crossed it in the observed history gives no signal. Use only price ratios, never price levels.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review roc-crude-gurrib-2024 --match yes` (or `--match no --note "..."`)
