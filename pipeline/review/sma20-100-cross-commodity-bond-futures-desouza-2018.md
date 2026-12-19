# SMA 20/100 Crossover Long/Short on Commodity and Treasury Futures (`sma20-100-cross-commodity-bond-futures-desouza-2018`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Examination of the profitability of technical analysis based on moving average strategies in BRICS (Matheus José Silva de Souza, Danilo Guimarães Franco Ramos, Marina Garcia Pena, Vinícius Amorim Sobreiro, Herbert Kimura, 2018). https://doi.org/10.1186/s40854-018-0087-z
- Found by: openalex (`doi:10.1186/s40854-018-0087-z#sma20-100-crossover-on-commodity-and-bond-futures`); text used: open-access PDF (https://jfin-swufe.springeropen.com/track/pdf/10.1186/s40854-018-0087-z), read in memory
- One of several strategies in this paper: SMA20/100 crossover on commodity and bond futures: Long/flat or long/short SMA20 vs SMA100 crossover on futures across energy (CL=F), metals (GC=F, HG=F), grains (ZC=F, ZS=F), Treasuries (ZN=F, ZB=F), with daily rebalancing and equal weights.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's SMA short/long crossover rule can be applied to CME futures on commodities and Treasuries using daily prices. It is a different asset class from the BRICS-stock-ETF main entry, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns from the futures series, build cumulative index, then rolling means (20 and 100). Use a 700-session window; the first valid signal needs 100 observations. Return the full target weight vector each day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sma20-100-cross-commodity-bond-futures-desouza-2018 --match yes` (or `--match no --note "..."`)
