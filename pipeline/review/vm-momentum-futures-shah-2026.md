# Variance-Managed Long-Only Momentum on Futures (`vm-momentum-futures-shah-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: A Simulation Gate Fails for Variance-Managed Long-Only Momentum on NSE Data (Mann Shah, 2026). https://doi.org/10.5281/zenodo.25047508
- Found by: openalex (`doi:10.5281/zenodo.25047508#variance-managed-momentum-on-futures`); text used: full text (https://zenodo.org/records/25047509/files/variance_managed_momentum_gate_paper.pdf), read in memory, references and proofs removed (1,830 characters)
- One of several strategies in this paper: Variance-managed momentum on futures: Monthly, hold in equal weight the top third by 12-1 month return of a multi-asset futures set (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F). Scale exposure by the inverse of the book's 126-day volatility with the paper's 0.25 floor, cap of 1 and 0.20 no-trade band, with the volatility target taken as the trailing median of that volatility.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper has no futures strategy, so this applies its long-only momentum and volatility-scaling rule to futures. Both review points were checked and the rules kept: the paper contains neither an 18-market list nor a top-third cut (these come from the earlier abstract-only description), and its stated book size is the top 20.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.84, annual return: 0.215, annual vol: 0.282
- Where: Table 2 and Section 5: managed book, lane C (2011-2021), exploratory run on Indian NSE stocks (not futures), net of costs and before tax; the return is CAGR.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, Rule); our own choice: The 40 CME futures universe replaces the paper's Indian shares.
- Rule 2: found in the paper (Section 1, Rule); our own choice: The 252-session counting window.
- Rule 3: found in the paper (Section 1, Rule); our own choice: Equal weighting.
- Rule 4: found in the paper (Section 1, Rule); our own choice: Rebuilding the book's daily returns as a cost-free equal-weight average.
- Rule 5: found in the paper (Section 1, Rule); our own choice: A trailing median over the available history replaces the fixed design span.
- Rule 6: found in the paper (Section 1, Rule)
- Rule 7: found in the paper (Section 1, Rule)
- Rule 8: found in the paper (Abstract); our own choice: Equal split of the exposure among the selected markets.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules and instruments use 40 futures, adding markets such as RTY, YM, BZ, RB, PL, 6C and 6S. The covered side strategy specifies 18: ES, NQ, ZN, ZB, CL, NG, GC, SI, HG, ZC, ZS, ZW, LE, HE, 6E, 6J, 6B, 6A. Rank only those.
- Rules hold the top 20 (about half of 40 markets). The covered side strategy holds the top third by 12-1 return in equal weight, which is 6 of the 18 when all are eligible. The paper's own book is far more selective than half: 20 of 300. (the paper: "rank the 300 most-traded ordinary NSE shares")

## Notes from extraction to coding
Month-end prices are the last session of each calendar month in the window; the decision date is the current month-end, so momentum = P[m-1] / P[m-12] - 1, where m is the current month-end index. For each past month-end with at least 12 earlier month-ends, apply the same eligibility filters (using data up to that date; if fewer than 252 sessions precede it, use what exists, still requiring 200 valid returns) and selection. Those holdings earn returns from the following session through the next month-end. A missing return for a held market on a day is skipped in the average.

Compute the rolling 126-session standard deviation (ddof=1) on the book return series. The volatility target is the median of all non-NaN rolling values up to the decision date.

For the band, replay over every month-end in the window that has a volatility estimate, in order. Start with held = 1. At each, compute target = clip(vol_target / vol_at_that_month_end, 0.25, 1), using the current decision date's vol_target. Set held = target if abs(target - held) >= 0.20 or target >= 1. The final held value is the exposure for today. Allow a small floating-point tolerance on the 0.20 comparison.

If no volatility estimate exists yet, use exposure 1. If no market is eligible, return all zeros. Break momentum ties by ticker order. Back-adjusted prices can be near or below zero in extreme cases; treat non-finite returns as missing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vm-momentum-futures-shah-2026 --match yes` (or `--match no --note "..."`)
