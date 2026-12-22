# SMA 50/200 Crossover Long/Short on Multi-Asset Futures (`sma50-200-cross-multiasset-futures-topiwala-2023`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Surviving Black Swans II: Timing the 2020–2022 Roller Coaster (Pankaj Topiwala, 2023). https://doi.org/10.3390/jrfm16020106
- Found by: openalex (`doi:10.3390/jrfm16020106#sma50-200-crossover-on-multi-asset-futures`); text used: open-access PDF (https://www.mdpi.com/1911-8074/16/2/106/pdf?version=1675939515), read in memory
- One of several strategies in this paper: SMA50/200 crossover on multi-asset futures: Daily long/short SMA50 vs SMA200 crossover on equally weighted futures across asset classes: ES=F, NQ=F, ZN=F, ZB=F, GC=F, CL=F, ZC=F, 6E=F. Each market gets weight ±1/8.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's SMA(50)/SMA(200) crossover (Algorithm 1) can be computed from daily closes. It is applied here as a long/short rule on eight futures across asset classes, which differs from the main entry's single-index version.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compare SMA50 and SMA200 of the adjusted futures series. If a back-adjusted price is non-positive (possible for CL), the comparison still works on levels, so no ratio is needed. When SMA50 equals SMA200 exactly, go short. Weights are computed from the signal every day, so unchanged signals give unchanged weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sma50-200-cross-multiasset-futures-topiwala-2023 --match yes` (or `--match no --note "..."`)
