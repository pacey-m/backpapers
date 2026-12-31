# Two-by-Two Carry Sort on Commodity Futures (`commodity-carry-hml-mancini-2013`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Liquidity in the Foreign Exchange Market: Measurement, Commonality, and Risk Premiums (Loriano Mancini, Angelo Ranaldo, Jan Wrampelmeyer, 2013). https://doi.org/10.1111/jofi.12053
- Found by: openalex (`doi:10.1111/jofi.12053#commodity-futures-carry-two-by-two`); text used: full text (https://infoscience.epfl.ch/bitstreams/bb64fd0d-8b3f-415d-a991-e20b033629ca/download), read in memory, references and proofs removed (9,057 characters)
- One of several strategies in this paper: Commodity futures carry, two by two: Our extension of the paper's sorting rule to another asset class: each month-end, go long the two commodity futures with the highest annualised roll yield and short the two with the lowest, equally weighted, among CL=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, ZC=F, ZS=F, ZW=F, ZM=F, ZL=F, LE=F and HE=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's carry portfolio (long the two exchange rates with the largest interest rate differential, short the two with the smallest) covers currencies only; this entry is our requested application of that same sort to commodity futures, with roll yield as the carry. The currency version is not repeated here because the paper's main strategy has its own entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The whole commodity universe
- Rule 2: found in the paper (Section 5.1, around equation (12)); our own choice: Roll yield in place of the interest differential; month-end formation
- Rule 3: found in the paper (Section 5.2, Risk Factors); our own choice: Equal weights of 50% each; application to commodity futures
- Rule 4: found in the paper (Section 5.2, Risk Factors); our own choice: Equal weights of 50% each; application to commodity futures
- Rule 5: found in the paper (Section 5.3, estimation details); our own choice: A single non-overlapping month-end portfolio

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry trades a two-by-two carry sort on 15 commodity futures. The paper has no commodity strategy: its HML sorts only currencies by interest rate differential (Section 5.2). Replace it with that sort: long the two highest-differential currencies against USD, short the two lowest, which G10 pairs and rates can compute.

## Notes from extraction to coding
Rank only markets with a finite roll yield on the decision date. If fewer than four are available, return all-zero weights. Break ties by the order of the universe list (stable sort). The absolute weights sum to exactly 2.0. No price history is needed for the signal, so the first decision can be the first month-end in the backtest. Return an explicit zero for every market not selected.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-carry-hml-mancini-2013 --match yes` (or `--match no --note "..."`)
