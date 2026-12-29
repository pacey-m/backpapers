# Monthly RSI 30/70 Rule on Multi-Asset Futures (`monthly-rsi-futures-hemdan-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Testing Weak-Form Market Efficiency in MENA Equity Markets: Evidence from Traditional Econometrics and Machine Learning Approaches (Mostafa Mohamed Hemdan, 2026). https://doi.org/10.64190/abj.2026.82
- Found by: openalex (`doi:10.64190/abj.2026.82#monthly-rsi-30-70-rule-on-multi-asset-futures`); text used: full text (https://aradojournal.org/index.php/abj/article/download/82/151), read in memory, references and proofs removed (13,371 characters)
- One of several strategies in this paper: Monthly RSI 30/70 rule on multi-asset futures: The same monthly 14-period RSI rule (long below 30, exit above 70) applied separately, in equal slices, to futures outside MENA equities: ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F and 6A=F, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a monthly Wilder 14-period RSI rule with 30/70 thresholds that needs only closing prices. It tests the rule on MENA equity indices, and here it is applied unchanged to a set of liquid futures markets.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The futures universe and equal 1/12 slices; the paper tests MENA indices one at a time.
- Rule 2: found in the paper (Section 3.2.5, pp. 179-180)
- Rule 3: found in the paper (Section 3.2.5, p. 179); our own choice: Use of percentage changes and the standard Wilder seeding.
- Rule 4: found in the paper (Section 3.2.5, p. 179); our own choice: Weight of 1/12.
- Rule 5: found in the paper (Section 3.2.5, p. 179); our own choice: Going flat rather than short.
- Rule 6: our own choice: Holding the latest signal's state between thresholds and starting flat.
- Rule 7: found in the paper (Section 3.2.5, p. 180); our own choice: Monthly reset to 1/12 and idle slices in cash.

## Notes from extraction to coding
Month-end closes are the last available close in each calendar month, and the decision date is the current month's point. At least 15 month-end closes are needed for the first RSI; until then the market is flat. If average loss is 0 and average gain is positive, RSI = 100. If both are 0, RSI = 50. To get the state, replay the RSI month by month over the available window and take the latest signal (<30 long, >70 flat). If the window holds no signal and the strategy already holds the market, stay long, so that an older buy is not lost as the window rolls. Otherwise stay flat. Weights are +1/12 or 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review monthly-rsi-futures-hemdan-2026 --match yes` (or `--match no --note "..."`)
