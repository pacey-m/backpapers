# Cointegration Pairs Trading Across Futures Categories (`pairs-futures-cross-kim-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A Study on Pairs Trading Performance in Global Futures Markets (Beomsu Kim, Heung Sik Choi, Sunwoong Kim, 2016). https://doi.org/10.7737/kmsr.2016.33.4.001
- Found by: openalex (`doi:10.7737/kmsr.2016.33.4.001`); text used: full text (https://koreascience.or.kr/article/JAKO201609636668755.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define a complete futures pairs-trading system (yearly cointegration selection, entry, exit and sizing rules) and report its yearly returns, and many of their dollar-settled markets are available as CME futures. The cross-category portfolio is described here because it is the new result the authors put forward.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, p. 5); our own choice: Restriction to 36 CME futures; category labels follow the paper's table.
- Rule 2: found in the paper (Section 4.3, p. 8); our own choice: Rescaling both series to 100 at the start of the formation window.
- Rule 3: found in the paper (Section 4.3, p. 8); our own choice: Discarding non-positive hedge ratios; equilibrium fixed at the formation regression line.
- Rule 4: found in the paper (Section 4.3, p. 8); our own choice: Maximum of 10 lags and the -3.44 critical value.
- Rule 5: found in the paper (Section 4.3, p. 8); our own choice: Tie-break by ADF statistic.
- Rule 6: found in the paper (Section 5.1, p. 10); our own choice: EMA initialisation and the exact end of the two-year sigma window.
- Rule 7: found in the paper (Section 5.1, p. 10)
- Rule 8: found in the paper (Section 5.1, p. 10); our own choice: The 3 sigma distance must be on the side that favours the trade.
- Rule 9: found in the paper (Section 5.1, p. 10)
- Rule 10: found in the paper (Section 5.1, p. 10); our own choice: Entry spread taken at the fill session's close; sigma frozen at the signal.
- Rule 11: NOT found in the paper
- Rule 12: found in the paper (Section 5.2, p. 10); our own choice: Conversion of the dollar stop amount into weights, netting across pairs and the 200% gross cap.
- Rule 13: NOT found in the paper

## Notes from extraction to coding
- Fit and select once per calendar year (cache by year) using only data dated before the first session of year Y.
- The function can rebuild its state deterministically: replay the year's sessions from the first session of Y through the current date (signals, fill on the following session, stop and 30-session count from the fill session). Emit weights only when the set of open positions changes, and on the first session of a year.
- While an order is pending (between signal and fill), do not generate a second signal for that pair. The stop and time exits are evaluated from the fill session onward.
- 'Rose three days then fell' means m[t-3]>m[t-4], m[t-2]>m[t-3], m[t-1]>m[t-2] and m[t]<m[t-1]. The mirror image applies for the long side.
- The sigma window uses the 504 sessions ending at t-1. If fewer common observations exist, use those available since the start of the formation window.
- Orthogonal regression: beta = (syy - sxx + sqrt((syy - sxx)^2 + 4*sxy^2)) / (2*sxy), with y = A, x = B, alpha = mean(A) - beta*mean(B). Skip if sxy <= 0. A is the market listed first in the universe; the resulting trades do not depend on this order.
- For SBC, compare all lag lengths on the same sample (the one allowed by 10 lags), then use the t-statistic of the chosen model. Computing the divergence period first avoids needless ADF regressions.
- The maximum divergence period counts consecutive sessions with the same sign of the spread, including runs at the start or end of the window.
- Missing prices: use common dates for a pair; do not trade a pair on a day when either leg has no price. A market without enough history is simply not eligible that year and must not delay the backtest.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review pairs-futures-cross-kim-2016 --match yes` (or `--match no --note "..."`)
