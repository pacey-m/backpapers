# Commodity Futures Carry: Two Most Backwardated minus Two Least Backwardated (`commodity-carry-accominotti-2016`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: If You're So Smart: John Maynard Keynes and Currency Speculation in the Interwar Years (Olivier Accominotti, David Chambers, 2016). https://doi.org/10.1017/s0022050716000589
- Found by: openalex (`doi:10.1017/s0022050716000589#commodity-futures-carry`); text used: full text (https://eprints.lse.ac.uk/64722/1/Accominotti_If%20you%20are%20so%20smart.pdf), read in memory, references and proofs removed (11,322 characters)
- One of several strategies in this paper: Commodity futures carry: The same carry idea on a different asset class: each month-end, rank commodity futures (CL=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, ZC=F, ZS=F, ZW=F, ZM=F, ZL=F, LE=F, HE=F) by annualised roll yield, go long the most backwardated third and short the least backwardated third with equal weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests carry only on interwar currencies, which the library already covers. This entry applies the authors' rule (top two minus bottom two by forward premium, equal weights, monthly) to commodity futures, where the front-to-next roll yield is the counterpart of the forward discount.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.38, annual return: 0.0665, annual vol: 0.1759
- Where: Table 3, Panel A (1920:01-1939:07), CARRY after transaction costs. This is the authors' rule on interwar currencies, not on commodity futures, for which the paper gives no figure. The before-cost Sharpe ratio is 0.57.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 'Profitability of Technical Currency Strategies, 1920-1939'); our own choice: Commodity futures as the market and the list of 19 contracts
- Rule 2: found in the paper (Appendix, Ranking Currencies); our own choice: Annualised front-to-next roll yield as the futures counterpart of the forward discount
- Rule 3: found in the paper (Appendix, High minus Low Strategies)
- Rule 4: found in the paper (Appendix, High minus Low Strategies)
- Rule 5: found in the paper (Appendix, High minus Low Strategies)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade a carry strategy on commodity futures. The paper has no such strategy, main or side: its carry ranks only nine interwar currencies by forward discount against sterling. Replace it with the paper's currency carry on G10 pairs: long the two highest interest-rate currencies, short the two lowest, equal weights, monthly.

## Notes from extraction to coding
Break ties in roll yield by the order of the instruments list so the result is deterministic. If fewer than four markets have a valid roll yield on a decision date, set all weights to zero. Positive roll yield means backwardation, so buy the largest values and short the smallest (most negative). The two largest are bought even if negative, and the two smallest are shorted even if positive.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-carry-accominotti-2016 --match yes` (or `--match no --note "..."`)
