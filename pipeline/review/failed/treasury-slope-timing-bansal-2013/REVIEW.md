# Treasury Futures Term-Spread Timing (`treasury-slope-timing-bansal-2013`)

- Outcome: **failed** on 2026-12-26 (AI-generated, unverified)
- Paper: A Long-Run Risks Explanation of Predictability Puzzles in Bond and Currency Markets (Ravi Bansal, Ivan Shaliastovich, 2013). https://doi.org/10.1093/rfs/hhs108
- Found by: openalex (`doi:10.1093/rfs/hhs108#treasury-futures-term-spread-timing`); text used: open-access PDF (https://red-files-public.s3.amazonaws.com/meetpapers/2012/paper_778.pdf), read in memory, references and proofs removed (5,743 characters)
- One of several strategies in this paper: Treasury futures term-spread timing: Following the paper's evidence that a steep yield curve predicts higher bond excess returns, at each month-end go long each of ZT=F, ZF=F, ZN=F and ZB=F when its annualised roll yield (the carry or slope) is above its trailing average, and short it when below.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper shows that yield-curve information predicts bond excess returns, and the slope of Treasury futures, read as their roll yield, can be traded directly with daily futures data. It is a time-series slope-timing rule on four Treasury contracts, although the paper tests return regressions rather than this trading rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The trailing average needs past month-end roll yields, not only today's. Take them from the engine's roll-yield data, restricted to dates on or before the decision date. Do not try to rebuild roll yield from price levels (they are back-adjusted). Do not keep state between calls if the history can be read directly. Month-end sessions are the last session of each calendar month in the price window, and the decision date counts as the current month-end. If a month-end roll yield is missing, skip that month, so the average uses the last 24 non-missing values. Use simple daily returns and the sample standard deviation (ddof=1) for volatility. If a market's volatility is missing or zero, give it weight 0 and compute base sizes over the remaining markets.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review treasury-slope-timing-bansal-2013 --match yes` (or `--match no --note "..."`)
