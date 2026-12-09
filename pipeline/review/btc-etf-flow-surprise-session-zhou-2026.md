# Spot Bitcoin ETF Flow Surprises and Overnight Bitcoin Returns (`btc-etf-flow-surprise-session-zhou-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: Spot Bitcoin ETF Flow Surprises and Bitcoin Price Adjustment Across Trading Sessions (Ningyu Zhou, Zhanat Zhussupova, Gulnara Shakirova, 2026). https://doi.org/10.55927/crypto.v5i2.10
- Found by: openalex (`doi:10.55927/crypto.v5i2.10`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The signal is the surprise in daily net creations and redemptions of US spot Bitcoin ETFs. No free daily price series provides fund flow data. The ETFs themselves only launched in January 2024, which is too late for the engine's history requirement anyway.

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
      `python -m pipeline review btc-etf-flow-surprise-session-zhou-2026 --match yes` (or `--match no --note "..."`)
