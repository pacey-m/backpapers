# Sign-Based Carry on Commodity and Treasury Futures (`carry-futures-burnside-2011`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Do Peso Problems Explain the Returns to the Carry Trade? (Craig Burnside, Martin Eichenbaum, Isaac Kleshchelski Y, Sergio Tavares Rebelo, 2011). https://doi.org/10.1093/rfs/hhq138
- Found by: openalex (`doi:10.1093/rfs/hhq138#sign-based-carry-on-commodity-and-treasury-futures`); text used: full text (http://www.kellogg.northwestern.edu/faculty/rebelo/htm/Carry-trade-May2008-v6.pdf), read in memory, references and proofs removed (4,417 characters)
- One of several strategies in this paper: Sign-based carry on commodity and Treasury futures: Applies the same rule to another asset class: at each month-end, go long each future with a positive roll yield and short each with a zero or negative one, in equal weights and gross exposure of 100%. Markets: CL=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, ZT=F, ZF=F, ZN=F, ZB=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests its carry rule only on currencies, but the same rule (equal weights, direction set by forward premium or discount, monthly) can be applied unchanged to commodity and Treasury futures, with the roll yield giving the sign. The paper's own currency version is covered by another entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.911, annual return: 0.0482, annual vol: 0.053
- Where: Table 2, equally weighted carry trade on up to 20 currencies against the US dollar, Feb 1976 to Jul 2009, no transaction costs. It is the same rule on a different market: the paper reports nothing for commodity or Treasury futures.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The whole list of futures markets; the paper's carry trade uses currencies.
- Rule 2: found in the paper (Section 2, around equation (4)); our own choice: Using the front-to-next roll yield on futures as the counterpart of the currency forward premium or discount.
- Rule 3: found in the paper (Section 1, Introduction); our own choice: Applying this to futures instead of currency forwards.
- Rule 4: found in the paper (Section 4.1); our own choice: n counts futures markets instead of currencies.
- Rule 5: found in the paper (Section 3, Data)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade carry on commodity and Treasury futures, but the paper contains no such strategy. Its carry trade uses only currency forwards (hedged with currency options); its other strategy is S&P 100 equity. The entry should be dropped, or replaced by the paper's equally weighted currency carry on G10 pairs.

## Notes from extraction to coding
On each month-end, include only markets with a finite roll yield and a valid price on the decision date. n counts only those, and excluded markets get weight 0. A roll yield of exactly 0 means short. Weights are +1/n or -1/n, so gross exposure is 1. If no market qualifies, hold nothing. No lookback is needed, so the first month-end in the backtest can trade.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-futures-burnside-2011 --match yes` (or `--match no --note "..."`)
