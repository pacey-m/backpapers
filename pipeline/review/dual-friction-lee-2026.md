# Dual-Friction Cross-Asset: Path-Efficient Momentum plus Month-End Rebalancing Flow (`dual-friction-lee-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Two Frequencies of Institutional Friction: Path-Efficient Cross-Asset Momentum and Month-End Rebalancing Flows (Juhan Lee, 2026). https://doi.org/10.5281/zenodo.25828536
- Found by: openalex (`doi:10.5281/zenodo.25828536`); text used: full text (https://zenodo.org/records/25828537/files/quantpedia_2027_paper.pdf), read in memory, references and proofs removed (3,636 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The second reader is right: the paper's primary strategy is DF-CA, which combines monthly path-efficiency momentum with the month-end rebalancing spread, and it can be computed in full on the paper's own ETFs. The forced changes are reading each signal one day earlier, using Yahoo's T-bill yield and earning no interest on cash.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.11, annual return: 0.1068, annual vol: 0.0803
- Where: Table 2, Panel C, row DF-CA (Primary, Causal RP), full sample 2007-2026, net of 5 bps one-way costs and 30 bps/yr short borrow; Sharpe on returns in excess of T-bills.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Introduction, contribution 3)
- Rule 2: found in the paper (Section 4.3, DF-CA); our own choice: Decisions at T-6 and T-1, forced by next-close execution.
- Rule 3: found in the paper (Section 3.1); our own choice: ^IRX in place of DTB3.
- Rule 4: found in the paper (Section 2.1); our own choice: Signal read one session before month-end.
- Rule 5: found in the paper (Section 4.1, SPE-LO); our own choice: Cash earns nothing; sample standard deviation.
- Rule 6: found in the paper (Section 4.2, step 1); our own choice: Cutoff at T-6 rather than T-5.
- Rule 7: found in the paper (Section 4.2, step 1)
- Rule 8: found in the paper (Section 4.2, step 2)
- Rule 9: found in the paper (Section 4.3, DF-CA); our own choice: Reconstruction of sleeve returns before costs and when the starting values apply.
- Rule 10: found in the paper (Section 4.3, DF-CA)
- Rule 11: found in the paper (Section 4.3, below Eq. (8))
- Rule 12: found in the paper (Algorithm 1, step 3)

## What a second reading of the paper found
Sent back for correction before the code was written.

- Entry trades only the MERF sleeve; the paper's main strategy, DF-CA, is computable. Add monthly top-5 positive-SPE (63/126/252 days), inverse-vol momentum across 12 ETFs; scale both sleeves by clip(0.085/√2 ÷ trailing 252-day sleeve volatility), bounds 0.35–1.00 (momentum) and 0.40–1.40 (MERF); cap gross at 2.0. (the paper: "our primary Dual-Friction Cross-Asset (DF-CA) strategy achieves")

## Notes from extraction to coding
Calendar: the code must know on date t how many NYSE sessions remain in the month without looking at future prices. Build the holiday calendar deterministically with pandas: New Year's Day, MLK Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas, with NYSE weekend observance (a Saturday 1 January is not moved to 31 December). Add the one-off closures 2018-12-05 and 2025-01-09. T-6 means exactly six sessions remain after t in the month; T-1 means exactly one remains.

State: the function should recompute everything from the price history on each decision date. At T-6, w1, m1 and m2 are those computed with data through the previous month's T-1. Past months' w1 and w2 for the sleeve history use the same formulas as live decisions (signal at T-1 and T-6).

History: the window holds at most about 700 sessions, enough for a 252-session signal plus 252 sleeve returns. The sleeve history starts once the first past T-1 with 252 excess returns is available. If the calculation has 252 or more sleeve returns, use the last 252.

^IRX may have gaps: forward-fill before lagging. The first daily return of a month uses the previous month's last close as its base.

If no ETF has a positive score, w1 is all zero. If the momentum signal cannot yet be computed, return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dual-friction-lee-2026 --match yes` (or `--match no --note "..."`)
