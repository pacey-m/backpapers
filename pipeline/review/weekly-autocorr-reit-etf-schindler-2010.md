# 200-Day Moving Average Timing of Listed Real Estate (`weekly-autocorr-reit-etf-schindler-2010`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Testing the Predictability and Efficiency of Securitized Real Estate Markets (Felix Schindler, Nico B. Rottke, Roland Füss, 2010). https://doi.org/10.1080/10835547.2010.12089867
- Found by: openalex (`doi:10.1080/10835547.2010.12089867`); text used: full text (https://madoc.bib.uni-mannheim.de/2477/1/dp09054.pdf), read in memory, references and proofs removed (7,712 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's trading strategy is a moving-average rule on listed real estate indices that switches into a money market investment on a sell signal. Daily closes of real estate ETFs and a T-bill ETF can test it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.1738, annual vol: None
- Where: Table 7, USA row, 200-day moving average with 0.1% transaction costs (October 1990 to December 2006; buy-and-hold 20.25%). US market only, with sale proceeds earning call money rates. The paper reports no Sharpe ratio values, only test results in Table 8.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, Moving Average Trend Indicators); our own choice: The ETF proxies VNQ and RWX and the equal 50% slices.
- Rule 2: found in the paper (Section 4.1); our own choice: Including today's close in the average.
- Rule 3: found in the paper (Section 4.1); our own choice: Keeping the previous state on an exact tie.
- Rule 4: found in the paper (Section 4.1); our own choice: BIL as the money market instrument; the estimate of time out of the market.
- Rule 5: found in the paper (Section 4.1, sample period)
- Rule 6: found in the paper (Section 4.1); our own choice: Execution at the next session's close and no rebalancing between signals.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules leave an 'out' slice in cash earning nothing. Section 4.1 invests sale proceeds at current call money rates. This is not forced, since short-term Treasury ETFs are available. Each 'out' slice should be held in a T-bill ETF (e.g. BIL or SHV). (the paper: "a conservative investment based on current call money rates is supposed")

## Notes from extraction to coding
Signals are computed on VNQ and RWX only; BIL has no signal. Derive each ETF's state from prices; in the rare case of an exact tie, look back to the last session where close and average differed. Require 200 valid closes before an ETF can be 'in'. Compare the state with the previous session's state (or current positions) and return 'no change' if neither ETF flipped, so that weights are not rebalanced daily. On the first call, always return target weights. When returning weights, give all three: VNQ and RWX at 0.5 or 0, and BIL at 0.5 times the number of 'out' ETFs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekly-autocorr-reit-etf-schindler-2010 --match yes` (or `--match no --note "..."`)
