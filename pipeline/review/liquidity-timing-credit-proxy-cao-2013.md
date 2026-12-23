# Market Liquidity Timing via Credit-Liquidity Proxy (`liquidity-timing-credit-proxy-cao-2013`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Can hedge funds time market liquidity? (Charles Cao, Yong Jun Chen, Bing Liang, Andrew W. Lo, 2013). https://doi.org/10.1016/j.jfineco.2013.03.009
- Found by: openalex (`doi:10.1016/j.jfineco.2013.03.009`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0304405X13000895/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It describes adjusting market exposure to aggregate liquidity conditions, which can be approximated with a price-based liquidity proxy (high-yield credit against Treasuries) that drives a SPY/IEF switch.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes. Need at least 7 month-ends of history before the first signal; before that, hold nothing. Ties (L equal to average) count as poor liquidity.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review liquidity-timing-credit-proxy-cao-2013 --match yes` (or `--match no --note "..."`)
