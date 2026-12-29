# Monthly Growth-Value Inertia, Benchmark-Hedged across Seven Equity Markets (`growth-value-inertia-r1000-salotra-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Inertia or Reversal? Cost-Aware Optimization of Growth–Value Rotation with Exchange-Traded Funds (Gourav Salotra, Eugene Pinsky, 2026). https://doi.org/10.3390/risks14110262
- Found by: openalex (`doi:10.3390/risks14110262`); text used: full text (https://www.mdpi.com/2227-9091/14/11/262/pdf), read in memory, references and proofs removed (12,962 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's main rule, monthly growth-value inertia on seven ETF triplets, needs only month-end adjusted closes, and all 21 ETFs have long histories. The paper's headline version is long-only, but it also tests the benchmark-hedged overlay pooled across the seven markets, which the library prefers and which is described here.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0104, annual vol: None
- Where: Table 12, Panel A, 'All seven triplets': mean active return 1.04% a year (arithmetic, HAC t = 1.68) of equal-weighted monthly inertia minus benchmark at 2 bps with next-open execution, from 3 October 2005 to 25 September 2026. No Sharpe ratio is reported for this pooled overlay. The Sharpe ratios in Table 6 are for long-only single-market rotations and are not comparable.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 6.1, Additional Multiplicity Controls; Table 1)
- Rule 2: found in the paper (Section 4.1, Signals and Observation Time)
- Rule 3: found in the paper (Section 1, Introduction)
- Rule 4: found in the paper (Section 4.1)
- Rule 5: found in the paper (Section 7.5, A Timing Benefit Rather Than a Factor Premium); our own choice: Trading the overlay as the portfolio instead of the long-only rotation that the paper presents as its main strategy.
- Rule 6: found in the paper (Section 4.1); our own choice: Using next-close rather than next-open execution (forced by the engine) and resetting sleeve weights monthly.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules short the benchmark ETF against each selected style ETF (gross 2, net 0). The paper's main strategy is fully invested, long-only rotation; the benchmark is only a comparison, and the overlay is a decomposition. Nothing forces the hedge. Each 1/7 sleeve should hold +1/7 in the selected style ETF, with no short. (the paper: "can a fully invested investor improve portfolio performance by moving between growth")

## Notes from extraction to coding
Take month-end closes as the last available adjusted close of each calendar month; the decision date is itself the month-end. Use 0.142857 for 1/7 so that floating-point rounding cannot push gross exposure above 2. Each triplet's spread uses only its own growth and value ETFs. For a zero spread, step back month by month to the last non-zero spread. If none exists, or a sleeve lacks two month-end prices, leave that sleeve at zero (both legs).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review growth-value-inertia-r1000-salotra-2026 --match yes` (or `--match no --note "..."`)
