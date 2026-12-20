# CSI 300 Moving-Average Crossover Trend (ASHR) (`ma-crossover-csi300-ashr-xiao-2026`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Qualitative Comparison of Trend Following and Mean Reversion Strategy in CSI 300 Index under the View of Risk Adjusted Return in Different Market State (肖丽恒, 2026). https://doi.org/10.61173/fe11342
- Found by: openalex (`doi:10.61173/fe11342#ma-crossover-trend-on-csi-300-etf`); text used: abstract only (no open full text)
- One of several strategies in this paper: MA crossover trend on CSI 300 ETF: Long ASHR when the 20-day SMA is above the 60-day SMA, otherwise flat, evaluated daily; the paper's trend-following counterpart.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The 20/60-day SMA crossover on the CSI 300 can be tested on daily closes of the ASHR ETF, a US-listed CSI 300 proxy. It is a long/flat trend rule, so it is distinct from the main Bollinger mean-reversion entry. Only the abstract is available, so the parameters are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pandas rolling means on the adjusted close. Return weight 1.0 if SMA20 > SMA60, else 0.0. Return 0 until 60 observations are available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-crossover-csi300-ashr-xiao-2026 --match yes` (or `--match no --note "..."`)
