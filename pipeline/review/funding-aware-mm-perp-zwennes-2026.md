# Funding-Aware Market Making in Bitcoin Perpetual Futures with a Learned Risk Clock (`funding-aware-mm-perp-zwennes-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: Market Making in Cryptocurrency Perpetual Futures with Discrete Funding Settlements: A Stochastic Control Extension and a Machine-Learned Risk Clock (Rowan Zwennes, 2026). https://doi.org/10.2139/ssrn.7744218
- Found by: ssrn (`doi:10.2139/ssrn.7744218`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper describes a tradable market-making strategy for Bitcoin perpetual futures, but it needs level-2 order book data, limit-order fills, fee tiers and funding settlement times. None of these can be built from daily or 1-minute price bars.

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
      `python -m pipeline review funding-aware-mm-perp-zwennes-2026 --match yes` (or `--match no --note "..."`)
