# Following Early-Buyer Wallet Groups on pump.fun Launches (`pumpfun-group-follower-gafarov-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: Early-Buyer Groups and Fast-Wallet Teams on a Bonding-Curve Launchpad: A Prospective Measurement Study of pump.fun on Solana (Fail Gafarov, 2026). https://arxiv.org/abs/2610.39458
- Found by: arxiv (`arxiv:2610.39458`); text used: arXiv HTML (https://arxiv.org/html/2610.39458)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's tradable rule is to follow coordinated wallet groups into new pump.fun tokens within seconds of launch. Its signal needs wallet-level on-chain trades, funding transfers and bonding-curve reserves at one-second resolution. No free daily or minute price series can approximate it, and the tokens have no Yahoo tickers.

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
      `python -m pipeline review pumpfun-group-follower-gafarov-2026 --match yes` (or `--match no --note "..."`)
