# G10 Currency Carry Trade, Top Quarter Minus Bottom Quarter (`fx-carry-distress-gyntelberg-2011`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: FX strategies in periods of distress (Jacob Gyntelberg, Andreas Schrimpf, 2011). https://econpapers.repec.org/article/bisbisqtr/1112e.htm
- Found by: openalex (`title:fx strategies in periods of distress#cross-sectional-carry-in-commodity-and-bond-futures`); text used: full text (https://www.bis.org/publications/fx-strategies-periods-distress_1.pdf), read in memory, references and proofs removed (4,679 characters)
- One of several strategies in this paper: Cross-sectional carry in commodity and bond futures: Each month, rank commodity and Treasury futures (CL=F, BZ=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, PA=F, ZC=F, ZS=F, ZW=F, KE=F, ZM=F, ZL=F, LE=F, HE=F, GF=F, KT=F, YO=F, CJ=F, TT=F, ZT=F, ZF=F, ZN=F, ZB=F) on annualised roll yield. Go long the top quarter and short the bottom quarter in equal weights, applying the paper's carry sort to other asset classes.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper has no commodity or bond futures carry strategy, but its own cross-sectional carry trade on currencies is fully defined and not yet in the library. It can be tested with G10 currency pairs and their interest rates.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.074, annual vol: 0.099
- Where: Table 1, p. 34, carry trade row, January 1985 to September 2011: 25 currencies against the US dollar, monthly, top versus bottom 25%, net of bid-ask costs. The Sharpe ratio is shown only in a graph (Graph 2), with no number given.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Risk-return profiles for different strategies, p. 32); our own choice: Restriction to the nine non-dollar G10 currencies
- Rule 2: found in the paper (Risk-return profiles for different strategies, pp. 32-33); our own choice: Use of the rate differential on the decision date; exclusion of currencies without data
- Rule 3: found in the paper (p. 33); our own choice: Rounding of the 25% group size
- Rule 4: found in the paper (p. 33)
- Rule 5: found in the paper (p. 33); our own choice: Each side sized at 100% of NAV

## What a second reading of the paper found
Sent back for correction before the code was written.

- The paper has no commodity or Treasury futures carry strategy, not even as a side test; its carry, momentum and term-spread sorts are all on currencies against USD. Replace with the paper's currency carry: monthly sort on forward discount/rate differential, long top 25%, short bottom 25%, equal weights, using available G10 data.

## Notes from extraction to coding
The engine's rate difference for a pair is taken to be base minus quote (what a long position in the pair earns); check this sign convention and reverse it for USD_XXX pairs so the signal is always the foreign rate minus the US rate. n = int(math.floor(N * 0.25 + 0.5)), where N is the number of currencies with data. Break ties by the order of the instruments list. If n is 0, hold nothing. Return full target weights at every month-end, with zero for unselected pairs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-carry-distress-gyntelberg-2011 --match yes` (or `--match no --note "..."`)
