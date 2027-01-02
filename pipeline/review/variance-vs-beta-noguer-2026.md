# Low-Variance Spread Minus Low-Beta Spread (`variance-vs-beta-noguer-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Low Risk, Momentum and the Choice of Benchmark (Miquel Noguer Alonso, 2026). https://doi.org/10.5281/zenodo.25396173
- Found by: openalex (`doi:10.5281/zenodo.25396173#low-variance-minus-low-beta-spread`); text used: full text (https://zenodo.org/records/25396174/files/Low_Risk_Momentum_and_the_Choice_of_Benchmark.pdf), read in memory, references and proofs removed (10,133 characters)
- One of several strategies in this paper: Low variance minus low beta spread: Monthly on individual stocks: long the low-minus-high decile spread sorted on 60-day total return variance, and short the low-minus-high decile spread sorted on market beta (June rankings, up to 60 months of data). The two market exposures largely cancel.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms and reports a long-short portfolio, the low-minus-high variance decile spread less the low-minus-high beta decile spread, and both signals can be computed from S&P 500 prices and market values. It uses different signals from the momentum entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0738, annual vol: None
- Where: Table 1, row Difference 1963-2025 (also Table 9, row V−B): arithmetic monthly mean times 12 of the variance spread less the beta spread, US value-weighted deciles, July 1963 to December 2025, before costs, at full size (our weights are half that size). No Sharpe ratio or volatility is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, Portfolio construction and estimated exposures); our own choice: S&P 500 members as the universe, trading at the next close, SPY as the market proxy
- Rule 2: found in the paper (Section 2.1, Portfolio construction and estimated exposures); our own choice: SPY as the market return, raw rather than excess returns
- Rule 3: found in the paper (Section 2.1, Portfolio construction and estimated exposures); our own choice: S&P 500 breakpoints; holding membership until the next June, dropping leavers and not adding joiners
- Rule 4: found in the paper (Section 2.1, Portfolio construction and estimated exposures)
- Rule 5: found in the paper (Section 2.1, Portfolio construction and estimated exposures); our own choice: decile breakpoints from S&P 500 members instead of NYSE stocks
- Rule 6: found in the paper (Section 2.1, Portfolio construction and estimated exposures); our own choice: resetting value weights to current market value every month
- Rule 7: found in the paper (Section 2.1, Portfolio construction and estimated exposures); our own choice: scaling both spreads by one half for the leverage limit
- Rule 8: found in the paper (Section 2.1, Portfolio construction and estimated exposures); our own choice: staying in cash until the first valid June ranking

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules re-form beta deciles every month among current members. The paper's beta portfolios are formed each June (only variance updates monthly), and nothing forces the change. Fix decile membership and breakpoints at each June month-end until the next June, dropping leavers; monthly market-value reweighting within those deciles can stay. (the paper: "The beta portfolios use June rankings from up to 60 monthly observations")

## Notes from extraction to coding
The beta decile assignment is set at each June month-end call and kept on the strategy object (ticker to decile) until the next June call. At later month-ends, keep only the stored tickers that are still members and have a price and a market value, then value-weight the lowest and highest stored deciles. Do not re-rank or move breakpoints between Junes.

If no stored assignment exists for the latest June on or before the decision date (for example, the first call falls after June), rebuild it deterministically from prices up to that June date. Use the members as of that date if the engine exposes them; otherwise use today's members with a valid June beta.

Monthly returns come from the last available close of each calendar month; do not forward-fill over missing months. Use the latest 60 monthly returns ending at that June, pair each stock with SPY on the months where the stock has a return, and require at least 24 pairs. Return all-zero weights until a June ranking has at least 100 members with a valid beta.

Variance uses the sample variance of simple daily returns in the last 60 sessions, with at least 20 non-missing values. Only rank stocks that have a price on the decision date. Break ties by ticker. Use rank-based bins of about n/10, and rank the two sorts independently, each over its own valid set.

Net the four legs per ticker before returning weights. SPY's weight is always 0, and SPY must not be ranked as a stock.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review variance-vs-beta-noguer-2026 --match yes` (or `--match no --note "..."`)
