# 11-Month Momentum Decile Spread (Korean Anomalies Study, on S&P 500) (`price-anomaly-composite-quintile-han-2020`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Market anomalies in the Korean stock market (Minyeon Han, Dong-Hyun Lee, Hyoung‐Goo Kang, 2020). https://doi.org/10.1108/jdqs-03-2020-0004
- Found by: openalex (`doi:10.1108/jdqs-03-2020-0004`); text used: full text (https://www.econstor.eu/bitstream/10419/337212/1/1764708873.pdf), read in memory, references and proofs removed (21,826 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's high-minus-low decile sorts include price-only signals. Its worked example, 11-month momentum held for one month, can be tested on S&P 500 stocks. The paper has no composite of anomalies, so the earlier entry is replaced.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.2, How to construct a portfolio); our own choice: S&P 500 universe instead of Korean stocks
- Rule 2: found in the paper (Section 2.2, How to construct a portfolio)
- Rule 3: found in the paper (Appendix A.1.2); our own choice: rounding of the decile size
- Rule 4: found in the paper (Section 4.1)
- Rule 5: found in the paper (Section 2.2, How to construct a portfolio); our own choice: equal weighting used instead of the main value weighting; 100% of NAV per leg
- Rule 6: found in the paper (Appendix A.1.2)

## Notes from extraction to coding
Take month-end closes as the last available close of each calendar month within the price window. With the decision month-end as index 0, signal = P[-1] / P[-12] - 1, where P[-k] is the month-end close k months earlier. Require at least 13 month-ends of window history; otherwise return no positions. Consider only the columns that are members on the decision date and have a non-NaN close that day. Sort with a stable sort, breaking ties by ticker. n = floor(N/10); long weights are +1/n and short weights -1/n. All other names get zero.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review price-anomaly-composite-quintile-han-2020 --match yes` (or `--match no --note "..."`)
