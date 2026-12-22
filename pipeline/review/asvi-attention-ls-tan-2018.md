# Abnormal Google Search Attention Long-Short in Borsa Istanbul (`asvi-attention-ls-tan-2018`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Investor attention and stock returns: Evidence from Borsa Istanbul (Selin Düz Tan, Oktay Taş, 2018). https://doi.org/10.1016/j.bir.2018.10.003
- Found by: openalex (`doi:10.1016/j.bir.2018.10.003`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S2214845018302497/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is abnormal Google search volume for individual Turkish stocks (ASVI), which no free daily price series can provide. The universe, BIST All Shares, is also unavailable to the engine.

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
      `python -m pipeline review asvi-attention-ls-tan-2018 --match yes` (or `--match no --note "..."`)
