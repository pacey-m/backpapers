# Put-Call Parity Deviations and Stock Returns (`put-call-parity-ivspread-cremers-2010`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Deviations from Put-Call Parity and Stock Return Predictability (Martijn Cremers, David Weinbaum, 2010). https://doi.org/10.1017/s002210901000013x
- Found by: openalex (`doi:10.1017/s002210901000013x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the implied-volatility gap between matched call and put options on each stock. That needs option-level data, which no free daily price series provides, even approximately.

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
      `python -m pipeline review put-call-parity-ivspread-cremers-2010 --match yes` (or `--match no --note "..."`)
