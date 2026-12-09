# Safe-First Risk Governance: Trend Confluence, Correlation Filter, Half-Kelly and Monte Carlo Ruin Gate (`safe-first-kelly-mc-governance-anwar-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: Safe First Dialectical Multiagent Risk Governance: Nonlinear Complementarity of Adversarial Consensus, Fractional Kelly Sizing, and Portfolio Monte Carlo Ruin Control (Mochamad Syaiful Anwar, 2026). https://doi.org/10.5281/zenodo.24864470
- Found by: openalex (`doi:10.5281/zenodo.24864470`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. Only the abstract is available, but every layer it names (lagged multi-timeframe trend confluence, 30-day correlation filter, rule-based entry veto, half-Kelly sizing, Monte Carlo ruin gate, 10% drawdown circuit breaker, Chandelier trailing stop) can be computed from daily closes. The test uses ETF proxies on a non-crypto universe because the engine cannot mix crypto with stocks and ETFs, so it is a loose, low-confidence approximation.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The strategy is path-dependent: keep state across calls for the internal NAV, running peak, lockout counter, entry date, highest close since entry, per-ETF re-entry blocks and previous target weights. Rebuild state deterministically if the engine re-instantiates the strategy. To compute the internal NAV, use daily returns from the previous decision close to the current close. Order of operations each session: (1) update internal NAV and check the circuit breaker; if in lockout, return all zeros and decrement the counter. (2) Apply Chandelier stops to held positions. (3) Compute eligibility, correlation filter, half-Kelly and the Monte Carlo gate. Skip an ETF if it lacks 250 sessions of history; if fewer than 250 rows are available for the Monte Carlo matrix, use what exists, with a minimum of 60. If var is 0 or NaN, set the weight to 0. Use the 'highest close since entry' from the engine's entry date when available; otherwise track it internally. Set the entry date when a weight goes from 0 to positive. Weight changes on held positions do not reset the entry.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review safe-first-kelly-mc-governance-anwar-2026 --match yes` (or `--match no --note "..."`)
