# Idiosyncratic Skewness (Growth Options) Long-Short on S&P 500 (`idio-skew-growth-options-ls-bali-2019`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Growth Options and Related Stock Market Anomalies: Profitability, Distress, Lotteryness, and Volatility (Turan G. Bali, Luca Del Viva, Neophytos Lambertides, Lenos G Trigeorgis, 2019). https://doi.org/10.1017/s0022109019000619
- Found by: openalex (`doi:10.1017/s0022109019000619`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it gives a priced factor based on expected idiosyncratic skewness that can be approximated from daily prices of S&P 500 stocks. I implemented a long-short sort on trailing idiosyncratic skewness.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pandas skew with the biased (population) estimator, or any consistent one. Skip stocks with too many missing returns. Return zero weights if fewer than 50 stocks qualify. SPY must always have weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review idio-skew-growth-options-ls-bali-2019 --match yes` (or `--match no --note "..."`)
