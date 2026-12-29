# SuperMACD Ignition Rule Extended to Futures (`supermacd-futures-chupp-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: SuperMACD: Eliminating Oscillator Whipsaws via Continuous Multi-Horizon Histogram Ignition (Richard Chupp, 2026). https://doi.org/10.2139/ssrn.7798579
- Found by: ssrn (`doi:10.2139/ssrn.7798579#supermacd-ignition-on-futures-across-asset-classes`); text used: full text (https://zenodo.org/records/24961691/files/SuperMACD_Paper_Richard_Chupp_revised%205.pdf), read in memory, references and proofs removed (1,335 characters)
- One of several strategies in this paper: SuperMACD ignition on futures across asset classes: The same five-engine ignition and exit state machine, run daily long and short with equal weight across active positions on ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F and 6A=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests only 50 US stocks, which another entry covers; this entry applies the authors' signal and state machine unchanged to liquid futures, an extension that is ours and not tested in the paper. Only the high/low-based ATR has to be approximated from settlement prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.74, annual return: 0.246, annual vol: None
- Where: Table 2, row '2. SuperMACD Opt.', p. 5: 50 US equities, January 2020 to October 2026, with the paper's commissions and slippage. This is a stock result; the paper reports nothing for futures.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, p. 5); our own choice: The futures universe (the paper tests only US stocks) and filling at the next close instead of the next open
- Rule 2: found in the paper (Section 2.1, p. 3)
- Rule 3: found in the paper (Section 2.1, p. 3); our own choice: ATR computed from close-to-close changes only, with Wilder smoothing
- Rule 4: found in the paper (Section 2.2, p. 3)
- Rule 5: found in the paper (Section 2.2, p. 4)
- Rule 6: found in the paper (Appendix A, p. 7)
- Rule 7: found in the paper (Appendix A, p. 7)
- Rule 8: found in the paper (Section 4.1, p. 5); our own choice: Total gross exposure of 100% of NAV

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry is labelled a side strategy on 14 cross-asset futures, but the paper has no futures strategy: every test and variant uses 50 US stocks. These are computable from the available data. Replace the futures universe with the paper's 50 stocks, or drop the entry if another already covers them.

## Notes from extraction to coding
Recompute the EMAs, ATR and state machine from the start of the history window on every call. State starts at 0, and the path dependence washes out quickly. Use adjust=False EMAs. Wilder ATR can be ewm(alpha=1/14, adjust=False) on |diff|, skipping the first NaN. Round I to 10 decimals before comparing it with +/-0.70 and +/-0.15 to avoid floating-point boundary errors. For a market with missing values, compute on its non-NaN closes. A market with fewer than about 60 observations, or no price on the decision date, gets state 0 and is not counted in N. Return full target weights every session, including all zeros when nothing is active.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review supermacd-futures-chupp-2026 --match yes` (or `--match no --note "..."`)
