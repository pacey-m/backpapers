# AI/HPC-Pivot Miners Minus Pure Miners Spread (`ai-pivot-minus-miner-spread-krause-2026`)

- Outcome: **published** on 2026-12-15 (AI-generated, unverified)
- Paper: From Bitcoin Mining to AI Infrastructure: Historical Equity Returns and Risk-adjusted Performance, 2022-2026 (David Krause, 2026). https://doi.org/10.2139/ssrn.7704941
- Found by: ssrn (`doi:10.2139/ssrn.7704941#ai-pivot-minus-pure-miner-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: AI-pivot minus pure-miner spread: Long an equal-weighted basket of AI/HPC-pivot miners (IREN, CIFR, WULF, APLD) and short an equal-weighted basket of mining-focused peers (MARA, RIOT, CLSK, BITF, HIVE, BTBT), each side 50% of NAV and rebalanced quarterly. This hedges out most of the shared Bitcoin exposure and isolates the AI-redeployment effect.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The long-short spread between AI/HPC-pivot miners and mining-focused miners can be built from daily adjusted closes of US-listed stocks. BITF has no Yahoo price data, so it is dropped and the short basket now has five names.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On non-quarter-end month-ends, return no change (keep current positions). On the first decision date, initialize the weights even if it is not a quarter-end. Handle NaN prices by dropping those names and re-splitting the side's 50% among the available ones. The long basket is 4 names at +0.125 each and the short basket is 5 names at -0.10 each.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ai-pivot-minus-miner-spread-krause-2026 --match yes` (or `--match no --note "..."`)
