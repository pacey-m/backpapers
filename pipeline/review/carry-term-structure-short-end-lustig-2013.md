# G10 Carry, Currency by Currency Against the Dollar (`carry-term-structure-short-end-lustig-2013`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: The Term Structure of Currency Carry Trade Risk Premia (Hanno N. Lustig, Andreas Stathopoulos, Adrien Verdelhan, 2019). https://doi.org/10.1257/aer.20180098
- Found by: openalex (`doi:10.1257/aer.20180098`); text used: full text (https://www.nber.org/papers/w19623.pdf), read in memory, references and proofs removed (11,090 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Table 2 states a complete monthly carry rule for each of nine G10 currencies against the dollar and reports the equal-weighted currency excess return, and it needs only current short rates and exchange rates. The paper's demeaned three-portfolio sort needs a 10-year history of interest rates that the engine cannot supply, and the bond and slope versions need foreign yields we do not have.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.47, annual return: 0.0259, annual vol: 0.0555
- Where: Table 2, Panel A (short-term interest rates), currency excess return columns, Equally-weighted row; annualised log returns, monthly data, 1/1975-12/2015, before trading costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1.1, Data; Table 2 notes (holding period))
- Rule 2: found in the paper (Table 2 notes)
- Rule 3: found in the paper (Section 1.3); our own choice: Holding no position when the two rates are exactly equal.
- Rule 4: found in the paper (Table 2 notes)

## Notes from extraction to coding
Each pair's interest-rate difference is taken to be base-currency rate minus quote-currency rate. With that convention, the weight of every pair is simply sign(difference)/9, including the USD_xxx pairs: a positive difference on USD_JPY means long USD, which is short the yen. Check the sign convention of the engine's rate field before relying on this. If a pair's rate or price is missing on a decision date, give it weight 0 and keep the others at 1/9, without renormalising. No price lookback is needed, so the first decision can be the first month-end of the backtest.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-term-structure-short-end-lustig-2013 --match yes` (or `--match no --note "..."`)
