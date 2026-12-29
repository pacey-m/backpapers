# Monthly Growth-Value Inertia (Russell 2000 Style ETFs) (`growth-value-inertia-r2000-salotra-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Inertia or Reversal? Cost-Aware Optimization of Growth–Value Rotation with Exchange-Traded Funds (Gourav Salotra, Eugene Pinsky, 2026). https://doi.org/10.3390/risks14110262
- Found by: openalex (`doi:10.3390/risks14110262#monthly-growth-value-inertia-russell-2000`); text used: full text (https://www.mdpi.com/2227-9091/14/11/262/pdf), read in memory, references and proofs removed (12,962 characters)
- One of several strategies in this paper: Monthly growth-value inertia, Russell 2000: The same monthly rule applied to small caps: at each month-end, hold 100% of IWO (Russell 2000 Growth) or IWN (Russell 2000 Value), whichever had the higher return over the month just completed. The benchmark is IWM.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines monthly inertia in full and reports it separately for the Russell 2000 triplet (IWM, IWO, IWN). It needs only daily adjusted closes of liquid US ETFs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.51, annual return: 0.1163, annual vol: None
- Where: Table 9, R2000 row, next-close columns: monthly inertia at 2 bps one-way cost, October 2001 to September 2026. The next-open main specification (Table 6) reports the same Sharpe of 0.51 and a CAGR of 11.74%.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 1, Section 3.1)
- Rule 2: found in the paper (Section 4.1, Signals and Observation Time)
- Rule 3: found in the paper (Section 1, Introduction)
- Rule 4: found in the paper (Sections 4.1 and 4.2)
- Rule 5: found in the paper (Section 4.1, next-close timing sensitivity)

## Notes from extraction to coding
Take month-end adjusted closes from the daily history (last session of each calendar month). The spread needs the current and previous month-end closes. On a zero spread return 'no change' if a position exists, otherwise 50/50. Weights are binary after the first signal, so no drift adjustment is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review growth-value-inertia-r2000-salotra-2026 --match yes` (or `--match no --note "..."`)
