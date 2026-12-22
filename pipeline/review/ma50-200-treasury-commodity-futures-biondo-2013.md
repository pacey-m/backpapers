# 50/200-Day MA Crossover Long/Short on Treasury and Commodity Futures (`ma50-200-treasury-commodity-futures-biondo-2013`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Are Random Trading Strategies More Successful than Technical Ones? (Alessio Emanuele Biondo, Alessandro Pluchino, Andrea Rapisarda, Dirk Helbing, 2013). https://doi.org/10.1371/journal.pone.0068344
- Found by: openalex (`doi:10.1371/journal.pone.0068344#ma-crossover-on-treasury-and-commodity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: MA crossover on Treasury and commodity futures: Long/short 50/200-day SMA crossover on ZN=F, ZB=F, CL=F, GC=F, HG=F, ZC=F, equal-weighted, daily rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's moving-average crossover rule can be applied to Treasury and commodity futures with daily settlement prices. This is a different market from the paper's stock indexes, so it is not a near-copy of the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use SMA on the back-adjusted close series (about 700 sessions of history are available, enough for 200). Weight = +1/6 if SMA50 > SMA200 else -1/6. If a market's data are missing on a date, set its weight to 0 and leave the others at 1/6.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma50-200-treasury-commodity-futures-biondo-2013 --match yes` (or `--match no --note "..."`)
