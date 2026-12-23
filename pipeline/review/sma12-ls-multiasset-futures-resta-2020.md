# 12-Day SMA Long/Short Rule on Multi-Asset Futures (`sma12-ls-multiasset-futures-resta-2020`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Technical Analysis on the Bitcoin Market: Trading Opportunities or Investors’ Pitfall? (Marina R. Resta, Paolo Pagnottoni, Maria Elena De Giuli, 2020). https://doi.org/10.3390/risks8020044
- Found by: openalex (`doi:10.3390/risks8020044#multi-asset-futures-12-day-sma-crossover`); text used: open-access PDF (https://www.mdpi.com/2227-9091/8/2/44/pdf?version=1588764710), read in memory
- One of several strategies in this paper: Multi-asset futures 12-day SMA crossover: Apply the same close-versus-12-day-SMA long/short rule, with equal weights of about 1/N, to futures across asset classes (ES=F, ZN=F, GC=F, CL=F, 6E=F, 6J=F, ZC=F). Rebalance daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's best daily rule (close versus 12-day SMA, long/short) can be applied directly to CME futures across asset classes, which differs from the Bitcoin main entry through its instruments.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use front-contract back-adjusted closes (ES=F etc.). SMA window is 12 sessions including today. If fewer than 12 observations exist, hold zero. Weights = sign/7.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sma12-ls-multiasset-futures-resta-2020 --match yes` (or `--match no --note "..."`)
