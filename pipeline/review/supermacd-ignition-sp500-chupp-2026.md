# SuperMACD Histogram Ignition on S&P 500 Stocks (`supermacd-ignition-sp500-chupp-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: SuperMACD: Eliminating Oscillator Whipsaws via Continuous Multi-Horizon Histogram Ignition (Richard Chupp, 2026). https://doi.org/10.2139/ssrn.7798579
- Found by: ssrn (`doi:10.2139/ssrn.7798579`); text used: full text (https://zenodo.org/records/24961691/files/SuperMACD_Paper_Richard_Chupp_revised%205.pdf), read in memory, references and proofs removed (1,335 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The full paper defines the ignition signal, entry and exit states and equal weighting precisely enough to run on daily S&P 500 stock prices. The main changes are a close-only stand-in for ATR, the point-in-time S&P 500 instead of the author's 50 selected stocks, and fills at the next close.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.74, annual return: 0.246, annual vol: None
- Where: Table 2, p. 5, row 2 'SuperMACD Opt.' (reference five-engine version), 50 US equities, 2020-2026.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, p. 5); our own choice: All point-in-time S&P 500 members; minimum of 150 closes.
- Rule 2: found in the paper (Table 1, p. 4); our own choice: Seeding each EMA with its first value.
- Rule 3: found in the paper (Section 2.1, p. 3); our own choice: ATR computed from close-to-close changes.
- Rule 4: found in the paper (Section 2.2, p. 3)
- Rule 5: found in the paper (Section 2.2, p. 4)
- Rule 6: found in the paper (Appendix A, p. 7)
- Rule 7: found in the paper (Appendix A, p. 7)
- Rule 8: found in the paper (Section 4.1, p. 5); our own choice: 100% gross exposure, daily reweighting, trading the short side.

## Notes from extraction to coding
Recompute the state machine for each stock from the start of the price window on every call (state starts at 0), so the function needs no stored memory. Compare the score with a tolerance of 1e-9: long if I >= 0.70 - 1e-9, short if I <= -0.70 + 1e-9, exit a long if I < 0.15 - 1e-9, exit a short if I > -0.15 + 1e-9. Treat velocity signs of tiny floating-point size (|d| < 1e-12) as zero. The first ATR value is seeded with the first absolute change. Work on each stock's non-missing closes; use vectorised or numpy loops, since there are about 500 columns. A stock that leaves the index gets weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review supermacd-ignition-sp500-chupp-2026 --match yes` (or `--match no --note "..."`)
