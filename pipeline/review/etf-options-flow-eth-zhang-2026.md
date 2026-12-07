# Contrarian ETH Call from 20-Day Crypto-ETF Options Flow (`etf-options-flow-eth-zhang-2026`)

- Outcome: **not_replicable** on 2026-12-06 (AI-generated, unverified)
- Paper: Options Flow in Spot Crypto ETFs Does Not Predict the Weekend: A Pre-Specified Null, a Contrarian Lead, and a Frozen Forward Test (Henry Zhang, 2026). https://arxiv.org/abs/2612.02319
- Found by: arxiv (`arxiv:2612.02319`); text used: arXiv HTML (https://arxiv.org/html/2612.02319)
- Model: claude-opus-5-5
- Decision: not_replicable. The only tradable rule in the paper, the frozen contrarian ETH call, is driven by premium-weighted bullish and bearish options prints on spot crypto ETFs from a commercial flow provider. No free daily price series can supply or approximate those prints. The paper itself claims no trading strategy, but the frozen rule can be stated precisely, so it is listed for reference.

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
      `python -m pipeline review etf-options-flow-eth-zhang-2026 --match yes` (or `--match no --note "..."`)
