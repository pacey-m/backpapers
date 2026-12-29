# 12-1 Momentum Winners against the Equal-Weight Universe (`xs-momentum-null-lalwani-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Beat the Drift, Not Zero: A Catalogue of Null Results for End-of-Day Trading Signals on the National Stock Exchange of India (Abhishek Lalwani, 2026). https://doi.org/10.5281/zenodo.25542745
- Found by: openalex (`doi:10.5281/zenodo.25542745`); text used: full text (https://zenodo.org/records/25542746/files/paper2_drift_benchmark_negative_results.pdf), read in memory, references and proofs removed (3,252 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's main candidate, 12-minus-1-month cross-sectional momentum, needs only past prices. It was tested on Indian F&O stocks, so S&P 500 members serve as the proxy, and it is measured as excess over the equal-weight universe rather than as winners minus losers.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, text below Table 1); our own choice: S&P 500 members replace the F&O stocks; the eligibility condition is ours
- Rule 2: found in the paper (Section 4.1, text below Table 1); our own choice: Exact month-end price convention
- Rule 3: our own choice: Top fifth as the winner group
- Rule 4: our own choice: Equal weights and 100% long exposure
- Rule 5: found in the paper (Section 3, item 3); our own choice: Trading the benchmark as a short leg of equal size
- Rule 6: found in the paper (Section 4.1, text below Table 1); our own choice: No stops or filters are mentioned

## Notes from extraction to coding
Take month-end closes from the daily history as the last close of each calendar month; the decision date is the latest month-end. The signal is month_end[-2] / month_end[-13] - 1. Drop stocks with a missing value at either point or no close on the decision date. Both legs use the same eligible set, so net exposure is zero and gross exposure is 1.6. Break ranking ties deterministically, for example by ticker. Return zero weight for any column that is not eligible.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review xs-momentum-null-lalwani-2026 --match yes` (or `--match no --note "..."`)
