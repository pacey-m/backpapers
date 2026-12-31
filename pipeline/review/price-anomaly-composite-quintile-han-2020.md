# Low minus High CAPM Idiosyncratic Volatility (Ivc1) (`price-anomaly-composite-quintile-han-2020`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Market anomalies in the Korean stock market (Minyeon Han, Dong-Hyun Lee, Hyoung‐Goo Kang, 2020). https://doi.org/10.1108/jdqs-03-2020-0004
- Found by: openalex (`doi:10.1108/jdqs-03-2020-0004#capm-idiosyncratic-volatility-deciles-ivc1`); text used: full text (https://www.econstor.eu/bitstream/10419/337212/1/1764708873.pdf), read in memory, references and proofs removed (21,826 characters)
- One of several strategies in this paper: CAPM idiosyncratic volatility deciles (Ivc1): Each month, sort S&P 500 stocks on the standard deviation of daily CAPM residuals over the past month (market proxy SPY, at least 15 observations). Buy the low-volatility decile and short the high-volatility decile for one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines Ivc1 (one-month CAPM idiosyncratic volatility deciles, held one month) in appendix A.6.2, and it needs only daily stock and market prices. Its value-weighted headline version needs market capitalisations, so the equal-weighted version the authors also report (Table 6) is used on S&P 500 stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, Data and categories); our own choice: S&P 500 members instead of Korean stocks; SPY as the market proxy
- Rule 2: found in the paper (Appendix A.6.2); our own choice: raw instead of excess returns; ddof=1; daily calendar-month window read from the 15-day requirement
- Rule 3: found in the paper (Appendix A.6.2)
- Rule 4: found in the paper (Appendix A.6.2); our own choice: breakpoints from all eligible stocks
- Rule 5: found in the paper (Section 2.2 (equal weighting) and Section 4.1 (High minus Low spread)); our own choice: equal weighting chosen over value weighting; sign reversed to long Low, short High
- Rule 6: found in the paper (Appendix A.6.2)

## Notes from extraction to coding
SPY is a column alongside the S&P 500 members: exclude it from ranking and give it weight 0. Compute returns without forward-filling missing prices. For each stock, run the regression on the days where both the stock and SPY returns are valid, and require at least 15 such days. Decile size is floor(N/10) stocks at each end of a stable sort by Ivc (ties broken by ticker). If fewer than 10 stocks are eligible, return all zeros. The first decision needs only the current month's returns plus the prior month-end close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review price-anomaly-composite-quintile-han-2020 --match yes` (or `--match no --note "..."`)
