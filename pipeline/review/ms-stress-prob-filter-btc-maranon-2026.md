# Two-State Volatility Regime Stress Filter on Bitcoin (`ms-stress-prob-filter-btc-maranon-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Persistence, duration and transition dynamics between stability and exchange-rate stress regimes in Bolivia’s parallel dollar market (2024–2026): evidence from an autoregressive Markov-switching model (Walter Manuel Marañon Quiñones, 2026). https://doi.org/10.31235/osf.io/jgcpt_v1
- Found by: openalex (`doi:10.31235/osf.io/jgcpt_v1`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper models USDT/BOB, which is not tradable with our data. Its core idea is a two-state volatility-switching filter whose stress probability serves as an early warning, and that can be turned into a risk-off rule on liquid crypto. Implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log returns over the last 365 sessions. Guard against a stress variance equal to or below the calm variance (return weight 0 if the data are degenerate). Normalise the filter probabilities at each step. Return weight 0 if fewer than 365 returns are available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ms-stress-prob-filter-btc-maranon-2026 --match yes` (or `--match no --note "..."`)
