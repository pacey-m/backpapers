# Change in Idiosyncratic Volatility Long-Short (S&P 500) (`ivol-ratio-pettersson-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Essays on Momentum and Risk (John Pettersson, 2015). http://hdl.handle.net/10138/155628
- Found by: openalex (`title:essays on momentum and risk#idiosyncratic-volatility-ratio-long-short-us-stocks`); text used: full text (https://helda.helsinki.fi/server/api/core/bitstreams/f1f32888-d604-41a7-9b14-d319c20148c0/content), read in memory, references and proofs removed (10,860 characters)
- One of several strategies in this paper: Idiosyncratic volatility ratio long-short (US stocks): Essay 3, footnote 3: each month sort stocks into five groups on the ratio of recent idiosyncratic volatility (12 months excluding the latest, Fama-French residuals) to its level over the preceding 36 months, buy the lowest group and short the highest, held one month. Uses S&P 500 members.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Essay 3 forms a long-short portfolio on the ratio of recent to past idiosyncratic volatility and reports its return. The signal needs only daily prices and factor proxies, and it differs from both momentum entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Essay 3, Section 3 (Empirical Results)); our own choice: S&P 500 members instead of all listed stocks; month-end decision on the last session.
- Rule 2: found in the paper (Essay 3, Section 2 (Preliminaries))
- Rule 3: found in the paper (Essay 3, Section 2, equation (1)); our own choice: The ETF proxies for the market, size and value factors.
- Rule 4: found in the paper (Essay 3, Section 2)
- Rule 5: our own choice: The minimum history, data coverage and stock count requirements.
- Rule 6: found in the paper (Essay 3, Section 2, equation (2))
- Rule 7: found in the paper (Essay 3, Section 2, footnote 3)
- Rule 8: found in the paper (Essay 3, Section 3); our own choice: Each leg sized at 100% of NAV.
- Rule 9: found in the paper (Essay 3, Section 3); our own choice: One-month holding is taken from the main analysis, as the footnote does not restate it.

## Notes from extraction to coding
- Request at least about 1,060 sessions of history. A decision needs the month-end close E48, that is 48 month-ends before the decision date. The first possible decision is around the end of January 2020.
- E_k is the last session of each calendar month present in the price index, and the decision date itself is E0.
- Compute the lagged market return on the full series before slicing the windows, so the first day of each window has its lag.
- For each stock, drop days where its return is missing. Do not forward-fill prices to create returns. Use numpy lstsq with an intercept, and take the residual standard deviation with ddof=1.
- Eligibility: the close at E48 is not NaN, and the share of non-missing returns is at least 0.9 in each window. Also skip a stock with no close on the decision date, or with zero past-window volatility.
- Group size is n // 5 for each extreme group. Sort by ratio, breaking ties by ticker.
- Drop the ETF columns from the ranking. Any ETF ticker must get weight 0.
- Each long name gets +1/n_group and each short name -1/n_group, so gross exposure is exactly 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ivol-ratio-pettersson-2015 --match yes` (or `--match no --note "..."`)
