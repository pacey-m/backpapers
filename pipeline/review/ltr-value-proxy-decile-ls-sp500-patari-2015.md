# S&P 500 Long-Term Reversal Decile Long-Short (Price-Based Value Proxy) (`ltr-value-proxy-decile-ls-sp500-patari-2015`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: A CLOSER LOOK AT VALUE PREMIUM: LITERATURE REVIEW AND SYNTHESIS (Eero J. Pätäri, Timo H. Leivo, 2015). https://doi.org/10.1111/joes.12133
- Found by: openalex (`doi:10.1111/joes.12133#sp500-long-term-reversal-value-proxy`); text used: abstract only (no open full text)
- One of several strategies in this paper: SP500 long-term reversal value proxy: Monthly on S&P 500 members: rank by return over the past ~480 sessions skipping the latest 21 sessions (a price-based value proxy); long the bottom decile and short the top decile, equal weight.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a value-premium review, available here only as an abstract. The price-based value proxy (long-term reversal, since long-run losers tend to be cheap stocks) can be implemented as a long-short portfolio on point-in-time S&P 500 members. It uses different instruments and a different signal from the review's main ETF value-growth spread.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use positional indexing on the window of the stocks' adjusted closes: p[-22] is close[t-21] and p[-481] is close[t-480]. Exclude stocks with NaN at either point. Decile size is max(1, floor(0.1*N)). Weights are +0.5/n_long and -0.5/n_short.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ltr-value-proxy-decile-ls-sp500-patari-2015 --match yes` (or `--match no --note "..."`)
