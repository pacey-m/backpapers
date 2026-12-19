# Forward CIP Trading Strategy (Betting on CIP Violations Shrinking) (`forward-cip-trading-du-2022`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Are Intermediary Constraints Priced? (Wenxin Du, Benjamin M. Hebert, Amy Wang Huber, 2022). https://doi.org/10.1093/rfs/hhac050
- Found by: openalex (`doi:10.1093/rfs/hhac050`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the covered interest parity (CIP) deviation, which needs forward FX rates and risk-free rates (OIS/LIBOR) at matched maturities. The engine has no such series, only spot FX and policy-rate differences. Substituting plain G10 carry would be a different strategy that the library already covers.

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
      `python -m pipeline review forward-cip-trading-du-2022 --match yes` (or `--match no --note "..."`)
