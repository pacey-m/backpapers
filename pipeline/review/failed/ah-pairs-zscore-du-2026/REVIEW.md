# A-H Dual-Listed Pairs Trading (Z-Score Spread Reversion) (`ah-pairs-zscore-du-2026`)

- Outcome: **failed** on 2026-12-09 (AI-generated, unverified)
- Paper: Stock connect and the decline of cross-market arbitrage: evidence from A–H pairs trading (科南 杜, Zach Zhizhong Zhou, Sihan Kang, Jun Li, 2026). https://doi.org/10.1080/13504851.2026.2770799
- Found by: openalex (`doi:10.1080/13504851.2026.2770799`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. A-H pairs trading only needs daily closes of the Shanghai/Shenzhen A-share and Hong Kong H-share lines of dual-listed companies, which Yahoo Finance carries. Only the abstract is available, so the formation window, entry and exit thresholds and holding limit are standard pairs-trading choices made by us.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track the state of each pair (open or flat, direction, entry date) from the position information the engine provides: the pair is open in direction +1 if the A-share weight is positive, and in direction -1 if it is negative. Count holding length in sessions on the engine calendar from the entry date. On days with no entry or exit, return the current weights unchanged ("no change"). If either leg's price is missing (NaN) on a decision date after forward-filling, take no new entry for that pair, but still allow exits computed from the last valid prices. The z-score uses ddof=1. A zero crossing means: for a short-A trade (entered at z>2), exit when z<=0; for a long-A trade (entered at z<-2), exit when z>=0. The stop applies when z>4 for short-A trades and z<-4 for long-A trades. HK tickers on Yahoo use four digits with leading zeros (0939.HK, 0857.HK, 0386.HK, 0914.HK).

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: 601398.SS: missing prices on 6 sessions, first 2020-01-31; 601939.SS: missing prices on 6 sessions, first 2020-01-31; 601988.SS: missing prices on 6 sessions, first 2020-01-31; 601318.SS: missing prices on 6 sessions, first 2020-01-31; 600036.SS: missing prices on 6 sessions, first 2020-01-31; 601628.SS: missing prices on 6 sessions, first 2020-01-31; 601857.SS: missing prices on 6 sessions, first 2020-01-31; 600028.SS: missing prices on 6 sessions, first 2020-01-31; 601088.SS: missing prices on 6 sessions, first 2020-01-31; 600585.SS: missing prices on 6 sessions, first 2020-01

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ah-pairs-zscore-du-2026 --match yes` (or `--match no --note "..."`)
