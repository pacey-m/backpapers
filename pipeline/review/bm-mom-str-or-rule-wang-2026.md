# Value OR Momentum OR Short-Term Reversal Boolean Rule (`bm-mom-str-or-rule-wang-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Logic of Factor Portfolios: Boolean Rules, Interactions, and Trading Costs (Ziyao Wang, Svetlozar T. Rachev, Frank J. Fabozzi, 2026). https://arxiv.org/abs/2611.09834
- Found by: arxiv (`arxiv:2611.09834#momentum-or-short-term-reversal-union-screen`); text used: full text (https://arxiv.org/html/2611.09834), read in memory, references and proofs removed (10,437 characters)
- One of several strategies in this paper: Momentum OR short-term reversal union screen: A price-only version of the paper's best three-literal searched rule (Online Appendix OA.4), which is an OR of book-to-market, momentum and short-term reversal; book-to-market is dropped because it needs accounting data. On S&P 500 members, monthly: go long stocks in the top half on 12-1 momentum OR the bottom half on last-month return, and short the stocks that fail both screens, equal-weighted within each leg.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Online Appendix OA.4 names the best three-signal rule, an OR of book-to-market, momentum and short-term reversal, and reports its t-statistic. The rule and the paper's twelve-signal eligibility filter can be built from S&P 500 prices and SEC accounts.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.1, Sample, signals, and timing); our own choice: S&P 500 members as the universe
- Rule 2: found in the paper (Section 5.1, Sample, signals, and timing); our own choice: fallback for missing equity; market value at end of month t; 548 days counted from fiscal year end
- Rule 3: found in the paper (Section 5.1, Sample, signals, and timing); our own choice: reading of t-12 to t-1 as end of month t-12 to end of month t-1
- Rule 4: found in the paper (Section 5.1, Sample, signals, and timing)
- Rule 5: found in the paper (Section 5.1, Sample, signals, and timing); our own choice: 36 monthly returns read as a month-end close in every month from t-36 to t
- Rule 6: found in the paper (Section 5.1, Sample, signals, and timing); our own choice: availability definitions for gross profitability, sales growth (one year) and net share issuance
- Rule 7: found in the paper (Section 5.2, Returns, breakpoints, and weights)
- Rule 8: found in the paper (Online Appendix OA.4, Results)
- Rule 9: found in the paper (Section 5.2, Returns, breakpoints, and weights); our own choice: 25th percentile of eligible S&P 500 members as the stand-in cap
- Rule 10: found in the paper (Section 2.2, From rules to portfolios)
- Rule 11: found in the paper (Section 5.1, Sample, signals, and timing)

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules require only three signals plus market value. The paper (Section 5.1) admits stocks only with all twelve, and ranks and medians use that universe. All twelve are computable from prices and accounts: require them, including at least 36 months of returns for long-term reversal and 24 for beta. (the paper: "A stock enters the universe only if all twelve signals are available")

## Notes from extraction to coding
Ask for at least 37 month-ends of daily history (about 800 sessions). Month-end closes are the close on the last session of each calendar month. Do not forward-fill a missing month-end price across months; a stock is ineligible if any required month-end close (t-36 through t) is NaN. Apply all eligibility filters first (non-financial, twelve-signal availability), then rank, then compute the cap, omega and fbar on that same set. A stock with a missing SIC code is kept. For dual share classes (for example GOOG/GOOGL), keep the ticker with the larger market value if they can be identified, for instance by identical filed accounts and period ends. 'At least six months' means the fiscal period end is on or before the decision date minus 6 calendar months. The previous annual report is the one whose period end is about one year (300 to 430 days) before that of the latest report. Use annual (fiscal-year) data only, not quarters. Rank the reversal signal on the negative of the month-t return. If fbar is 0 or 1, or no stock is eligible, hold nothing (this is the case until 36 months of prices exist). Weights sum to zero by construction; do not normalise the legs to 100%.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bm-mom-str-or-rule-wang-2026 --match yes` (or `--match no --note "..."`)
