# 10-Day SMA Cross Long/Short on a Multi-Asset Futures Basket (`sma10-cross-futures-basket-chong-2010`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: A Comparison of Stock Market Efficiency of the BRIC Countries (Terence Tai‐Leung Chong, Sam Ho-Sum Cheng, Elfreda Nga-Yee Wong, 2010). https://doi.org/10.4236/ti.2010.14029
- Found by: openalex (`doi:10.4236/ti.2010.14029#sma10-cross-long-short-on-futures`); text used: open-access PDF (http://www.scirp.org/journal/PaperDownload.aspx?paperID=3209), read in memory
- One of several strategies in this paper: SMA10 cross long/short on futures: The same 10-day SMA cross, held long or short until the opposite cross, on ES=F, ZN=F, GC=F, CL=F, 6E=F and ZC=F at equal notional weights, rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's 10-day SMA cross rule (long on an upward cross, short on a downward cross, held until the opposite cross) is simple to code. This entry applies it to six CME futures across asset classes, which keeps it distinct from the BRIC index entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Position is stateless: sign(index - SMA10), keeping the previous sign on exact equality. Because the position is held until the opposite cross, this equals the paper's cross-and-hold rule. Build the index from daily returns of the futures series. Weights are +/-1/6 each, with no cash drag concerns for futures.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sma10-cross-futures-basket-chong-2010 --match yes` (or `--match no --note "..."`)
