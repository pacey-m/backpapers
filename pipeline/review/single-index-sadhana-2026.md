# Single Index Model Stock Selection, Market-Hedged (`single-index-sadhana-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Risk-Return Analysis for Investment Opportunities in the Automobile Sector (Sadhana S U, Manoj Kumara N V., 2026). https://doi.org/10.5281/zenodo.25593837
- Found by: openalex (`doi:10.5281/zenodo.25593837`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core method, Sharpe's Single Index Model for picking and weighting stocks by excess return to beta, needs only past prices and a market index. The paper's Indian auto stocks cannot be traded faithfully here, so the rule is applied to S&P 500 members and hedged with SPY.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes are the last available close of each calendar month within the history passed in, with the decision date as the current month-end. If fewer than 24 month-ends are available for SPY and BIL, hold nothing. S&P 500 data starts in 2016, so the first full window is at the end of December 2017. Do not forward-fill a stock's missing month-end price; drop the stock instead. Exclude SPY and BIL from the candidate stocks. Use ddof=1 for Vm and for the covariance in beta. C* is taken at the largest k with ERB_k > C_k, not at the first failure.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review single-index-sadhana-2026 --match yes` (or `--match no --note "..."`)
