# Avoid the Winners in Commodity Futures (Annual) (`avoid-winners-commodity-veksler-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Avoid the Winners? Momentum and Reversal Among Single-Market Equity ETFs (Vitaly Veksler, Saiteja Puppala, Eugene Pinsky, 2026). https://doi.org/10.3390/ijfs14120345
- Found by: openalex (`doi:10.3390/ijfs14120345#avoid-the-winners-in-commodity-futures`); text used: full text (https://www.mdpi.com/2227-7072/14/12/345/pdf), read in memory, references and proofs removed (20,850 characters), cut to the first 200,000 of 200,607 characters
- One of several strategies in this paper: Avoid the winners in commodity futures: At each year-end, rank commodity futures (CL=F, NG=F, GC=F, SI=F, HG=F, PL=F, ZC=F, ZS=F, ZW=F, KT=F, YO=F, CJ=F, TT=F, LE=F, HE=F) on their past-year return, go long all of them in equal weights and short the top third in equal weights. Hold for one year.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests its rule only on single-country equity ETFs, but its annual winners-against-the-equal-weighted-universe spread can be applied unchanged to commodity futures using daily settlement prices. The commodity market is our transfer, not something the authors test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, p. 12); our own choice: Commodity futures and the choice of the fifteen contracts
- Rule 2: found in the paper (Section 3.2, p. 14); our own choice: Choice of the annual frequency among the five tested
- Rule 3: found in the paper (Section 3.2, p. 14 (the formation period equals the holding period))
- Rule 4: found in the paper (Section 3.2, p. 14)
- Rule 5: found in the paper (Section 3.2, p. 14); our own choice: Holding the Winners short
- Rule 6: found in the paper (Section 3.3, p. 15)
- Rule 7: found in the paper (Section 5.10, p. 39 (Winners minus EW spread)); our own choice: Trading the spread with the sign reversed (long equal-weighted, short Winners), without the volatility scaling of that robustness test

## Notes from extraction to coding
Call frequency is monthly. Rebalance when the decision date is the last session of December: the month of the date is 12. If the strategy holds no positions yet (first call), rank using the two most recent completed year-end closes in the history (last session of year Y-1 and of year Y-2, relative to the current year Y) and enter the target weights. Otherwise return 'no change' outside December. Compute formation returns as price ratios on the back-adjusted series, taking the last available close on or before each year's final session. A future without a valid close at both year-ends is left out of that year's ranking and both legs: the long leg is then 1/N over the N eligible futures and the Winners remain the top five, each at -1/5. Break ties by the order of the instruments list. The roll yield is not used.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review avoid-winners-commodity-veksler-2026 --match yes` (or `--match no --note "..."`)
