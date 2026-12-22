# 12-1 Price Momentum Decile Long-Short on S&P 500 (Quant Meltdown factor) (`momentum-12-1-decile-ls-sp500-khandani-2010`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: What happened to the quants in August 2007? Evidence from factors and transactions data (Amir E. Khandani, Andrew W. Lo, 2010). https://doi.org/10.1016/j.finmar.2010.07.005
- Found by: openalex (`doi:10.1016/j.finmar.2010.07.005#price-momentum-long-short-12-1`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1386418110000261)
- One of several strategies in this paper: Price momentum long-short (12-1): Monthly, rank S&P 500 members on their 12-month return skipping the latest month. Go long the top decile and short the bottom decile, dollar neutral.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract lists price momentum (12-1) as one of the long/short equity factors, and it can be computed from daily closes of S&P 500 members. It is a different signal from the paper's main reversal entry, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use positions by row index: price at t-21 sessions over price at t-252 sessions. Drop stocks with NaN in either value. Decile size = max(1, floor(0.1*N)). Equal weights within each leg; sum long = 0.5, sum short = -0.5.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-12-1-decile-ls-sp500-khandani-2010 --match yes` (or `--match no --note "..."`)
