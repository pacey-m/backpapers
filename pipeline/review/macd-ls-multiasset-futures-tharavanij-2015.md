# MACD Signal-Line Long-Short on Multi-Asset Futures (`macd-ls-multiasset-futures-tharavanij-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Performance of technical trading rules: evidence from Southeast Asian stock markets (Piyapas Tharavanij, Vasan Siraprapasiri, Kittichai Rajchamaha, 2015). https://doi.org/10.1186/s40064-015-1334-7
- Found by: openalex (`doi:10.1186/s40064-015-1334-7#macd-long-short-on-multi-asset-futures`); text used: open-access PDF (https://springerplus.springeropen.com/counter/pdf/10.1186/s40064-015-1334-7), read in memory
- One of several strategies in this paper: MACD long-short on multi-asset futures: Apply the 12/26/9 MACD signal-line crossover, long or short, to ES=F, ZN=F, CL=F, GC=F, ZC=F, 6E=F and 6J=F, equal-weighted, rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's MACD signal-line crossover (12/26/9, long and short) can be computed from daily closes. It is applied here to CME futures across equity, bond, energy, metals, grain and currency markets. The paper tested only Southeast Asian equity indices, so this is a different asset class from the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Reconstruct the return index from daily returns of the futures series (ratio of consecutive adjusted closes minus 1) and compute the EMAs on it. Start trading once at least 26+9 observations exist. The state persists, so track it by recomputing the full MACD/signal series within the window and taking the sign of the latest difference. Treat a future with missing data on a date as weight 0 for that day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review macd-ls-multiasset-futures-tharavanij-2015 --match yes` (or `--match no --note "..."`)
