# Treasury Timing with the Bond-Stock Beta (`bond-stock-beta-timing-leombroni-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Risk and Return in Government Bonds (Matteo Leombroni, Carolin E. Pflueger, Aditya Sunderam, 2026). https://doi.org/10.2139/ssrn.7697798
- Found by: ssrn (`doi:10.2139/ssrn.7697798`); text used: full text (https://www.nber.org/system/files/working_papers/w35973/w35973.pdf), read in memory, references and proofs removed (10,330 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms no portfolio, but it reports that the Treasury risk premium rises with the bond-stock beta and is negative when bonds hedge stocks, and this signal can be computed from Treasury and equity-index futures. The trading rule is therefore ours, and the authors find the link with realized returns, without hindsight controls, weak and statistically insignificant.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, Expected Bond Excess Returns); our own choice: The futures contracts ZT, ZF and ZN as stand-ins, and ES as the stock market
- Rule 2: found in the paper (Section 1, Introduction (Treasury panel)); our own choice: Monthly returns taken from month-end futures prices
- Rule 3: found in the paper (Section 3.1, Bond Betas, Equation (10))
- Rule 4: found in the paper (Section 1.1, Literature Review); our own choice: Long or short on the sign of the beta with a zero cut-off
- Rule 5: found in the paper (Section 3.1, Realized Bond Excess Returns); our own choice: Overlapping monthly portfolios to hold for 12 months
- Rule 6: found in the paper (Section 3.2, U.S. Expected Excess Returns vs. Betas); our own choice: Equal notional weights of one third per maturity and no scaling

## Notes from extraction to coding
Use month-end closes up to and including the decision date. A beta needs 60 monthly returns (61 month-end prices) for both the Treasury future and ES=F. The 12 signals are the betas recomputed at each of the last 12 month-ends, each over its own trailing 60 returns, so the full position needs 72 month-end prices. With futures data from January 2012 this is reached at the end of December 2017, so the backtest can start in January 2018. Request all available history rather than a fixed window that might cut below 72 month-ends. If no signal exists yet for a maturity, its weight is 0. Always set ES=F to 0. The function is stateless: recompute the 12 signals on every call.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bond-stock-beta-timing-leombroni-2026 --match yes` (or `--match no --note "..."`)
