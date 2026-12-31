# Quintile Momentum Long-Short on S&P 500 Stocks (JSE anomaly study) (`momentum-sorted-ls-sp500-hoffman-2012`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Stock return anomalies: Evidence from the Johannesburg Stock Exchange (Alwyn Jakobus Hoffman, 2012). https://doi.org/10.1080/10293523.2012.11082542
- Found by: openalex (`doi:10.1080/10293523.2012.11082542`); text used: full text (https://repository.nwu.ac.za/bitstream/10394/10773/1/2-12Stockreturnanomalies%20iaj-75-no-2-hoffman-final.pdf), read in memory, references and proofs removed (4,540 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Of the paper's seven sorting variables, only momentum can be computed from prices alone, and its monthly quintile long-short sort can be tested on point-in-time S&P 500 members. The other six need share counts or accounting data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1 Data used); our own choice: S&P 500 members instead of JSE shares
- Rule 2: found in the paper (Section 3.5, p. 27)
- Rule 3: found in the paper (Section 3.1 Data used); our own choice: Applying it as 24 month-end closes at each decision date
- Rule 4: found in the paper (Section 3.2 Defining the indicators, p. 25)
- Rule 5: found in the paper (Section 3.5, p. 26); our own choice: Rounding the group size down and the 100-stock minimum
- Rule 6: found in the paper (Section 3.5, p. 27); our own choice: Equal weighting chosen from the paper's two weightings; 100% of NAV per leg

## Notes from extraction to coding
Take month-end closes as the last session of each calendar month in the price window; the decision date is month-end t. Signal = P[t-1] / P[t-12] - 1. Eligibility needs non-missing closes at all 24 month-ends t-23..t. If the window holds fewer than 24 month-ends, return all-zero weights. Data begins in January 2016, so the December 2017 month-end is the first with 24 month-ends; do not require more history than that. Group size k = floor(N/5). Break ties deterministically by ticker name (stable sort on columns sorted alphabetically). Weights are +1/k and -1/k. Only today's members are eligible; names that are no longer members get zero weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momentum-sorted-ls-sp500-hoffman-2012 --match yes` (or `--match no --note "..."`)
