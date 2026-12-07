# Bitcoin Timing with Spot Bitcoin ETF Net Flows (`btc-etf-flow-timing-fabus-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Spot Bitcoin ETF flows and Bitcoin returns: Timestamp alignment and asymmetric feedback (Juraj Fabuš, Lukáš Vartiak, Natália Stalmašeková, Eva Kicová, 2026). https://doi.org/10.1016/j.frl.2026.111142
- Found by: openalex (`doi:10.1016/j.frl.2026.111142`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The tradable idea is to time Bitcoin with the daily net creations/redemptions of U.S. spot Bitcoin ETFs. Those flows come from shares-outstanding and fund-flow data, which no free daily price series provides (the engine has no volume or fund data). The ETFs also only launched in January 2024, after the engine's ticker cutoff of 2022-12-07.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-etf-flow-timing-fabus-2026 --match yes` (or `--match no --note "..."`)
