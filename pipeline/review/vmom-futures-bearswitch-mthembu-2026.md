# Volatility-Managed Futures Momentum with Bear-Market Switch (`vmom-futures-bearswitch-mthembu-2026`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Six Remixed Anomalies, One Frozen Test: Volatility-Managed Momentum with a Bear-Market Switch Survives; the Turn of the Month Does Not (Sihlangu Mthembu, 2026). https://doi.org/10.5281/zenodo.24629009
- Found by: openalex (`doi:10.5281/zenodo.24629009#volatility-managed-futures-momentum-with-bear-switch`); text used: full text (https://zenodo.org/records/24629010/files/Mthembu-2026-Six-Remixed-Anomalies.pdf), read in memory, references and proofs removed (2,882 characters)
- One of several strategies in this paper: Volatility-Managed Futures Momentum with Bear Switch: Apply the main rule to a cross-section of commodity, bond and currency futures (for example CL=F, GC=F, HG=F, ZC=F, ZS=F, ZN=F, ZB=F, 6E=F, 6J=F, 6A=F): long past 12-month (skip 1) winners and short losers, scaled to 12% volatility over 126 days, and closed when ES=F's 24-month return is negative. Monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper has no futures test of its own, but its surviving rule (momentum factor scaled to 12% volatility, off when the stock market's two-year return is negative) can be applied to a momentum factor built from commodity, bond and currency futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.56, annual return: 0.083, annual vol: 0.121
- Where: Table 3, 'Both (the shortlisted strategy)', holdout 2000-2026. This is for the Fama-French US stock momentum factor, not futures, with a cap of 2, and is before the factor's own trading costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The futures markets and the use of ES=F as signal only; the paper uses the US stock momentum factor.
- Rule 2: our own choice: 12-month signal skipping 1 month; the paper takes the Fama-French factor as given.
- Rule 3: our own choice: Top and bottom 30% with equal weights on futures.
- Rule 4: found in the paper (Section 4, p. 6); our own choice: Annualisation by 252 and squared returns without removing the mean.
- Rule 5: found in the paper (Section 2.2, p. 3); our own choice: Cap lowered from 2 to 1 to fit the engine's gross exposure limit.
- Rule 6: found in the paper (Section 2.2, p. 3); our own choice: ES=F as the market.
- Rule 7: our own choice: Equal per-market weights within each futures leg, scaled by the exposure.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The paper contains no futures momentum strategy, main or side. Its survivor times the Fama-French US stock momentum factor; its only other implementation is a long-only S&P 500 momentum tilt. Replace this entry with the stock momentum strategy, building the long-short factor from S&P 500 members, or drop it.
- Halving every weight turns the paper's 12% volatility target into 6% at all times. The leverage limit does not force this. Keep 12%, set L = min(1, 0.12/volatility), and give each leg L (weights ±L/k). Only the cap then changes, and gross stays at or below 2. (the paper: "momentum factor each month to a 12% volatility target, capped at 2")

## Notes from extraction to coding
Month-end closes are the last available close in each calendar month, with the decision date as the current month-end. The 126-day factor history needs the legs formed at each of roughly the previous 7 month-ends, each using its own 12-month signal and eligibility. All of this fits within 700 sessions. A daily factor return uses only markets in that day's legs with a valid return; average over those. The factor return used for volatility is the unscaled +1/-1 factor. If fewer than 126 daily factor returns, or fewer than 25 month-ends for ES=F, or N < 4, return all-zero weights. Break ties in the ranking by ticker order. If volatility is zero or NaN, hold nothing. Return an explicit 0 for ES=F and for unselected markets. Guard against floating-point gross exposure slightly above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vmom-futures-bearswitch-mthembu-2026 --match yes` (or `--match no --note "..."`)
