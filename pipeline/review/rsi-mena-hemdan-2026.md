# Monthly RSI 30/70 Rule on MENA Equity Markets (`rsi-mena-hemdan-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Testing Weak-Form Market Efficiency in MENA Equity Markets: Evidence from Traditional Econometrics and Machine Learning Approaches (Mostafa Mohamed Hemdan, 2026). https://doi.org/10.64190/abj.2026.82
- Found by: openalex (`doi:10.64190/abj.2026.82#monthly-rsi-30-70-rule-on-multi-asset-futures`); text used: full text (https://aradojournal.org/index.php/abj/article/download/82/151), read in memory, references and proofs removed (13,371 characters)
- One of several strategies in this paper: Monthly RSI 30/70 rule on multi-asset futures: The same monthly 14-period RSI rule (long below 30, exit above 70) applied separately, in equal slices, to futures outside MENA equities: ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F and 6A=F, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states its own monthly 14-period RSI 30/70 long-or-out rule on MENA equity indices and reports its returns, and it can be computed in full from prices. It tests no futures version, so this follows the authors' rule on the five MENA markets that have a usable US-listed country ETF.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2.5, p. 179); our own choice: Equal 20% slices and the use of the five markets with a usable ETF are ours; the paper tests each of eleven indices separately.
- Rule 2: found in the paper (Section 3.2.5, p. 179); our own choice: The simple-average seed is the standard Wilder convention; the paper does not spell it out.
- Rule 3: found in the paper (Section 3.2.5, p. 179); our own choice: Holding the position between the two thresholds is the standard reading of buy and exit signals.
- Rule 4: found in the paper (Section 3.2.5, p. 180); our own choice: Resetting invested slices to 20% each month is our choice.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules drop Kuwait because its ETF (KWT, from 2020) would delay the backtest. Kuwait is one of the paper's eleven markets and the data force no such exclusion. Add KWT as a fifth slice once it has 15 month-end closes, trading the other four from their earlier start. (the paper: "Egypt, Bahrain, Kuwait, Oman, 
Qatar, Saudi Arabia, UAE, Israel, Lebanon, Tunisia, and Morocco")

## Notes from extraction to coding
Month-end closes are the last close of each calendar month in the history, including the decision date. Treat each ETF separately and drop its leading NaNs (KSA starts in September 2015, KWT in September 2020). An ETF with fewer than 15 month-end closes gets weight 0. Replay the signals over all month-ends in the window that have an RSI, and take the latest one below 30 (invested) or above 70 (out). If there is none in the window, stay invested if the ETF is currently held and stay out otherwise. If average loss is 0 and average gain is positive, RSI = 100; if both are 0, RSI = 50. Use strict inequalities. Return the full target weights each month (0.20 or 0 per ETF).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rsi-mena-hemdan-2026 --match yes` (or `--match no --note "..."`)
