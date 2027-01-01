# Betting Against Beta in Treasury Futures (`bab-treasury-frazzini-2014`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Betting against beta (Andrea Frazzini, Lasse Heje Pedersen, 2014). https://doi.org/10.1016/j.jfineco.2013.10.005
- Found by: openalex (`doi:10.1016/j.jfineco.2013.10.005#bab-in-treasury-etfs`); text used: full text (https://doi.org/10.3386/w16601), read in memory, references and proofs removed (13,800 characters)
- One of several strategies in this paper: BAB in Treasury ETFs: Rank SHY, IEF, TLT and LQD by their beta to the bond market. Go long the low-beta ETFs and short the high-beta ones, with each side scaled to equal beta. Monthly rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper has its own betting-against-beta factor on US Treasuries, sorted across maturities, and it can be tested with CME Treasury futures, which the paper's appendix also uses. The authors keep corporate bonds in a separate factor, so LQD does not belong in it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.85, annual return: None, annual vol: 0.0232
- Where: Table VI, BAB factor column, US Treasury bonds 1952-2009 (cash Fama bond portfolios, excess of T-bills, gross of costs). The appendix Table B8 futures version (2-year and 30-year, 1991-2009) reports a Sharpe ratio of 0.67.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Appendix B, Table B8 description); our own choice: Using all five CME Treasury contracts; the paper's futures test uses the 2-year and 30-year.
- Rule 2: found in the paper (Section II, Estimating Betas); our own choice: Window limited by available history; ignoring partial months.
- Rule 3: found in the paper (Section II, data on US Treasury bonds); our own choice: The five futures stand in for all bonds.
- Rule 4: found in the paper (Section II, Estimating Betas, equation 14); our own choice: No shrinkage, based on the Treasury tables' betas and leverage.
- Rule 5: found in the paper (Section II, Constructing Betting-Against-Beta Factors); our own choice: The exact rank-weight formula.
- Rule 6: found in the paper (Section II, Constructing Betting-Against-Beta Factors); our own choice: Holding nothing if a side's beta is not positive.
- Rule 7: our own choice: Gross exposure cap of 2, required by the engine; monthly holding follows the paper.

## Notes from extraction to coding
Month-end price = last available close of each calendar month in the window; the decision date is the current month-end. Drop the first month in the window if it may be partial: only use it as a starting price if it is the true last session of its month (the last observation of that month in the window always is). With N monthly returns, the regression with one lag has N-1 observations; take N as up to 36 returns and require N >= 12. Prices are back-adjusted, so use only ratios. Break ties in beta ranking by the universe order (ZT, ZF, ZN, ZB, UB). If any contract lacks enough data, hold nothing. Negative individual betas are allowed as long as bL and bH are positive; a very small bL is handled by the gross-exposure scaling.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bab-treasury-frazzini-2014 --match yes` (or `--match no --note "..."`)
