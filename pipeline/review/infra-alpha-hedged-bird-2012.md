# Synthetic Infrastructure: Covered Calls plus Inflation-Linked Bonds (`infra-alpha-hedged-bird-2012`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Infrastructure: Real Assets and Real Returns (Ron Bird, Harry Liem, Susan Thorp, 2012). https://doi.org/10.1111/j.1468-036x.2012.00650.x
- Found by: openalex (`doi:10.1111/j.1468-036x.2012.00650.x`); text used: full text (https://www.uts.edu.au/sites/default/files/wp11.pdf), read in memory, references and proofs removed (4,378 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors' own strategy is a synthetic asset made of a covered-call index and inflation-linked bonds, with weights re-estimated monthly against infrastructure and utility returns. Its US leg can be tested with liquid ETFs; the market-hedged alpha trade in the earlier entry is not something the paper proposes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.066, annual vol: 0.067
- Where: Table 7, US 'Replicator' column (out of sample, January 1998 to December 2009, monthly data). The paper gives a reward-to-risk ratio of 1.0, which is return divided by risk without subtracting the risk-free rate, so it is not entered as a Sharpe ratio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 7, p. 17); our own choice: The ETF proxies PBP, TIP and XLU
- Rule 2: found in the paper (Section 7, pp. 17-18); our own choice: The cap of about 700 sessions on the window; log returns follow the paper's data description
- Rule 3: found in the paper (Section 7, p. 18); our own choice: Holding nothing when there are fewer observations
- Rule 4: found in the paper (Section 7, p. 17); our own choice: No intercept, weights summing to 1 and limited to the range 0 to 1
- Rule 5: found in the paper (Section 7, p. 18)

## Notes from extraction to coding
Month-end closes are the last available session of each calendar month in the history passed in; the current decision date is the latest one. The first month in the window may be partial, but its month-end close is still valid. Drop months where any of the three prices is missing. If sum(x*x) is zero, use w = 0.5. Return XLU with weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review infra-alpha-hedged-bird-2012 --match yes` (or `--match no --note "..."`)
