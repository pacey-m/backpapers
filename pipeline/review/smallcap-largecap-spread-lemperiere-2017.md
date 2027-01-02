# Small-Minus-Large US Index Spreads at Constant Risk (`smallcap-largecap-spread-lemperiere-2017`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Risk Premia: Asymmetric Tail Risks and Excess Returns (Y. Lempérière, C. Deremble, T. T. Nguyen, P. Seager, M. Potters, J. P. Bouchaud, 2017). https://arxiv.org/abs/1409.7720
- Found by: arxiv (`arxiv:1409.7720#small-minus-large-cap-index-spread`); text used: full text (https://arxiv.org/html/1409.7720), read in memory, references and proofs removed (5,601 characters)
- One of several strategies in this paper: Small-minus-large cap index spread: Long a small-cap index and short the matching large-cap index in equal dollars, holding no mid caps, scaled by the spread's own 20-day volatility and rebalanced daily. The paper builds this for ten countries, including the US S&P and Russell indices.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state and test long small-cap, short large-cap index portfolios run at roughly constant risk, and both US versions in their table (S&P and Russell) can be traded with ETFs. It is an equity size spread, so it is distinct from the FX carry entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 2, last column, gives separate Sharpe ratios for the two US portfolios: 0.32 for S&P (data from 1990) and 0.07 for Russell (data from 1978). The paper reports no figure for the two combined, so none is entered.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, discussion of Table 2); our own choice: Choice of the two US families among the ten, the exact large and small indices, and the ETFs IJR, SPY, IWM and IWB
- Rule 2: found in the paper (Table 2 caption); our own choice: Use of adjusted (total return) closes
- Rule 3: found in the paper (Section 2.2, footnote 6); our own choice: Span convention, use of absolute returns and conversion to annualised standard deviation
- Rule 4: found in the paper (Section 3, discussion of Table 2); our own choice: 5% volatility target, cap of 1.0, daily resizing
- Rule 5: our own choice: Equal risk budgets for the S&P and Russell pairs in one portfolio

## What a second reading of the paper found
Sent back for correction before the code was written.

- Only the S&P pair (IJR/SPY) is traded. Table 2 also builds a separate US Russell small-minus-large portfolio, computable with US ETFs, so dropping it isn't forced. Add long IWM, short IWB, scaled by that spread's own 20-day volatility, alongside the S&P pair with equal risk budgets. (the paper: "across the 10 cases we have investigated, only the Netherlands and New Zealand")

## Notes from extraction to coding
Align the four ETFs' closes on common sessions and compute simple daily returns. Pairs: (IJR, SPY) and (IWM, IWB); d = r_small - r_large. For each pair, sigma = d.abs().ewm(span=20, adjust=True, min_periods=20).mean().iloc[-1] on all history up to the decision date, times sqrt(pi/2)*sqrt(252). If a pair's sigma is NaN or zero, that pair gets zero weight and the other keeps its own half budget. Otherwise w = 0.5*min(1.0, 0.05/sigma), so total gross exposure is at most 2. No rebalancing band.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review smallcap-largecap-spread-lemperiere-2017 --match yes` (or `--match no --note "..."`)
