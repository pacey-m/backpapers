# Tapered Volatility Targeting on Bond, Commodity and Currency Futures (`tapered-voltarget-futures-patel-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: When a shock leaves the window: Trading less at the same signal age (Zeel Patel, 2026). https://doi.org/10.5281/zenodo.25791664
- Found by: openalex (`doi:10.5281/zenodo.25791664#tapered-volatility-targeting-on-non-equity-futures`); text used: full text (https://zenodo.org/records/25791665/files/When%20a%20shock%20leaves%20the%20window.pdf), read in memory
- One of several strategies in this paper: Tapered volatility targeting on non-equity futures: Apply the same tapered variance filter and min(1, 10% / volatility) sizing daily to equal slices of ZN=F, GC=F, CL=F, ZC=F and 6E=F, long only.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The reviewer is right that the paper tests only equity series, but this entry is assigned as a transfer of its rule to non-equity futures, and the US equity version is already in the library. The markets therefore stay, and the entry now states plainly that the paper does not test or propose them.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The five futures markets, equal 20% slices and long-only holding of each
- Rule 2: found in the paper (Filter design, p. 2); our own choice: Simple returns of back-adjusted futures used as excess returns
- Rule 3: found in the paper (Filter design, p. 2)
- Rule 4: found in the paper (From a signal to a trade, p. 2); our own choice: Applying it to futures, the 20% slice multiplier and leaving unused capital unallocated across markets
- Rule 5: found in the paper (From a signal to a trade, p. 2)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry trades a five-market portfolio of Treasury, gold, crude, corn and euro futures, which the paper never tests or proposes. Its six series are all equity markets. Replace it with the paper's strategy: taper-sized US equity exposure (e.g. SPY or ES), min(1, 10%/√V), with the remainder in bills. (the paper: "Daily equity and cash simulations, January 1991 through October 2026.")

## Notes from extraction to coding
Compute d(k) and the 27 weights once from the exact fractions; do not renormalise them (they sum to 1 up to rounding, and the weight on ages 0-13 equals c). Compute each market's returns on its own non-missing prices and use its latest 27 returns. Until a market has 27 returns, give it weight 0. Return all five targets on every session, not 'no change'. Long-only weights are between 0 and 0.20.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tapered-voltarget-futures-patel-2026 --match yes` (or `--match no --note "..."`)
