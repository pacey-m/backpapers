# Cross-Asset Futures Momentum, 30/30 Winners minus Losers (`futures-xsmom-artmann-2012`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Determinants of Expected Stock Returns: Large Sample Evidence from the German Market (Sabine Artmann, Philipp Finter, Alexander Kempf, 2012). https://doi.org/10.1111/j.1468-5957.2012.02286.x
- Found by: openalex (`doi:10.1111/j.1468-5957.2012.02286.x#cross-asset-futures-momentum-30-30`); text used: full text (https://www.econstor.eu/bitstream/10419/70130/1/736358048.pdf), read in memory, references and proofs removed (8,807 characters)
- One of several strategies in this paper: Cross-asset futures momentum (30/30): The paper's momentum rule applied to futures on equity indices, Treasuries, energy, metals, grains, livestock and currencies: each month rank by the return from month t-12 to t-2, go long the top 30% and short the bottom 30% with equal weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a momentum hedge portfolio (return from month t-12 to t-2, top 30% minus bottom 30%, equal-weighted, re-formed monthly) that needs only prices. Here the authors' rule is applied unchanged to a cross-section of futures markets.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The futures universe and the eligibility condition.
- Rule 2: found in the paper (Section 2, Sample and Firm Characteristics)
- Rule 3: found in the paper (Section 4.2, Factors); our own choice: Rounding of the 30% group size.
- Rule 4: found in the paper (Section 4.2, Factors); our own choice: Scaling each leg to 100% of NAV.
- Rule 5: found in the paper (Section 4.2, Factors)

## Notes from extraction to coding
Take month-end prices as the last available close in each calendar month of the history passed in; the decision date is the current month-end (month m). Use prices[m-1] / prices[m-12] - 1, so at least 13 month-end observations including m are needed. Skip markets with a missing value at either point. If no market is eligible, return all zeros. Break ties deterministically by the order of the instruments list (stable sort). Make sure the sum of absolute weights does not exceed 2 through floating-point error. With all 35 markets eligible, k = 11.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-xsmom-artmann-2012 --match yes` (or `--match no --note "..."`)
