# Sparse 600-Day Moving Average Long/Short on Multi-Asset Futures (`sparse-ma-ls-multiasset-futures-chang-2018`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Long Run Returns Predictability and Volatility with Moving Averages (Chia‐Lin Chang, Jukka Ilomäki, Hannu Laurila, Michael J. McAleer, 2018). https://doi.org/10.3390/risks6040105
- Found by: openalex (`doi:10.3390/risks6040105#sparse-ma-long-short-on-multi-asset-futures`); text used: open-access PDF (https://www.mdpi.com/2227-9091/6/4/105/pdf?version=1537609933), read in memory
- One of several strategies in this paper: Sparse MA long/short on multi-asset futures: Apply the same sparse (every 22nd session, about 600-session) MA rule to ES=F, ZN=F, GC=F, CL=F and 6E=F, long when the close is above the average and short otherwise, equal-weighted with each weight at most 0.4 in absolute value, rebalanced weekly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's sparse moving-average timing rule (a long window sampled every 22nd session) uses only closing prices, so it can be applied to CME futures across five asset classes as a long/short rule, which is distinct from the main DJIA entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build each market's index as cumprod(1 + pct_change) of the provided back-adjusted prices over the window (about 700 sessions). Sample the index at positions -1, -23, ..., -595 relative to the last row (28 points). Compare the last value to their mean. Target weight = +0.4 if above, -0.4 otherwise; if any market lacks 595 rows, set its weight to 0. Gross is at most 2.0 with 5 markets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sparse-ma-ls-multiasset-futures-chang-2018 --match yes` (or `--match no --note "..."`)
