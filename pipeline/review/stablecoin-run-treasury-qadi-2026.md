# Stablecoin Panic Redemptions as a Treasury Flight-to-Quality Signal (`stablecoin-run-treasury-qadi-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Stablecoin Runs as Safe-Asset Stress Signals: Episode-Level Evidence for Central Bank Surveillance (Ahmad Qadi, Hui Gong, Francesca Medda, 2026). https://arxiv.org/abs/2611.26180
- Found by: arxiv (`arxiv:2611.26180`); text used: arXiv HTML (https://arxiv.org/html/2611.26180)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper is mainly a surveillance study, but it implies a tradable idea: large panic-driven stablecoin redemptions precede falling Treasury yields over the next ten days. The core signal is net redemptions measured from changes in token units outstanding (market cap divided by price), and supply or market-cap history is not in any free daily price series the engine provides. The engine also cannot combine crypto-pair signals with Treasury ETFs.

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
      `python -m pipeline review stablecoin-run-treasury-qadi-2026 --match yes` (or `--match no --note "..."`)
