# 10-Day Moving Average Long/Flat on Six Cross-Asset Futures (`ma10-longflat-six-futures-ahmad-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Assesing Performance of Moving Average Investment Timing Strategy Over the UK Stock Market (Muhammad Ishfaq Ahmad, Wang Guohui, Muhammad Yasir Rafiq, Mudassar Hasan, Ata-Ul-Haq Chohan, Anika Sattar, 2017). https://doi.org/10.1353/jda.2017.0077
- Found by: openalex (`doi:10.1353/jda.2017.0077#ma10-long-flat-on-multi-asset-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: MA10 long/flat on multi-asset futures: On each of ES=F, ZN=F, GC=F, CL=F, 6E=F and ZC=F, go long when the return index is above its 10-day moving average and stay flat otherwise. Use equal 1/6 weights and rebalance daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's 10-day moving-average long/flat timing rule needs only daily prices. It can be applied to six CME futures across five asset classes, which differs from the paper's UK stock-quintile test.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Back-adjusted prices can be non-positive or non-comparable in level, so build the index from daily returns (pct_change of the series; guard against division by non-positive prices) before the SMA. If fewer than 10 observations exist for a future, hold 0 in it. Weights are 1/6 each, long or flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma10-longflat-six-futures-ahmad-2017 --match yes` (or `--match no --note "..."`)
