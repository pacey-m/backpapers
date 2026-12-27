# Sign-Pattern Matching Long-Short in S&P 500 Stocks (`sign-pattern-stocks-hughes-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: A sharp memory threshold for adapting to unknown signal strength in predictable returns (Tyler B. Hughes, 2026). https://doi.org/10.5281/zenodo.25626928
- Found by: openalex (`doi:10.5281/zenodo.25626928#sign-pattern-matching-long-short-on-s-p-500-stocks`); text used: open-access PDF (https://zenodo.org/records/25626929/files/when-can-one-trading-rule-match-two-signal-strengths-v1.pdf), read in memory
- One of several strategies in this paper: Sign-pattern matching long-short on S&P 500 stocks: For each point-in-time S&P 500 member, score the latest 3-day up/down pattern by the signs that followed it (with a one-day gap) over the past 500 sessions. Each week, go long the top decile and short the bottom decile by standardised score, in equal weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's repeated-word sign score can be computed from daily closes alone, so it can be applied stock by stock to point-in-time S&P 500 members. The test is a loose proxy, because the paper is pure theory with no market data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Compute returns without forward-filling (for example `prices / prices.shift(1) - 1`, or `pct_change(fill_method=None)`). Keep NaN as NaN when taking signs, so that a comparison like `r > 0` does not turn missing returns into -1.
- Take the last 501 rows of the price frame, which gives at most 500 returns. All of i-2, i-1, i and i+2 must fall inside those returns. The latest usable i is t-2, whose following sign is the one at t.
- A pattern can be encoded as an integer from 0 to 7 and computed vectorised across stocks.
- To stop floating-point rounding from pushing gross exposure above 2, use weights of +/- (1 - 1e-9)/k.
- Sort by (z, ticker) so the result is deterministic. Rounding z (for example to 12 decimals) before sorting keeps ties stable.
- The first decisions in early 2018 have about 500 sessions of history, which is enough.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sign-pattern-stocks-hughes-2026 --match yes` (or `--match no --note "..."`)
