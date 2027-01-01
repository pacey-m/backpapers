# Cross-Asset Futures Momentum (Up Minus Down) (`futures-momentum-daniel-2015`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Overconfident Investors, Predictable Returns, and Excessive Trading (Kent Daniel, David A. Hirshleifer, 2015). https://doi.org/10.1257/jep.29.4.61
- Found by: openalex (`doi:10.1257/jep.29.4.61#cross-asset-futures-momentum`); text used: full text (https://www.nber.org/papers/w21945.pdf), read in memory, references and proofs removed (14,795 characters)
- One of several strategies in this paper: Cross-Asset Futures Momentum: The momentum rule applied monthly to futures on equity indices (ES=F, NQ=F, RTY=F), Treasuries (ZT=F, ZN=F, ZB=F), energy, metals, grains, livestock and currencies: go long markets whose past 12-month return is positive and short those where it is negative.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper, a review article, defines a price momentum portfolio (long what rose over the past period, often 12 months, short what fell) and notes that momentum also appears in currencies, commodity futures and government bonds. That rule can be applied unchanged to CME futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.2, Return Predictability); our own choice: The specific list of 35 futures markets.
- Rule 2: found in the paper (Section 2.3, description of the UMD portfolio); our own choice: Month-end closes, no skipped month, and no position on a zero return or short history.
- Rule 3: found in the paper (Section 2.3, description of the UMD portfolio); our own choice: Equal weights within each side, $1 long and $1 short scaling applied to this portfolio, and flat when one side is empty.
- Rule 4: found in the paper (Section 2.3, description of the SMB portfolio); our own choice: Monthly formation and holding for the momentum portfolio; the quoted sentence refers to the size portfolio.

## Notes from extraction to coding
Take month-end closes as the last available close of each calendar month in the history up to the decision date. The return needs 13 month-end observations. Use ratios of the back-adjusted prices only. Exclude markets with missing values at either end of the lookback. Gross exposure is exactly 2 when both sides are non-empty; make sure floating-point rounding does not push the sum of absolute weights above 2. Markets that are excluded or have no position get weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-momentum-daniel-2015 --match yes` (or `--match no --note "..."`)
