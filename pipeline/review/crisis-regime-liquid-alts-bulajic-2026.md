# Crisis-Regime Rotation Among Liquid Alternative ETFs (`crisis-regime-liquid-alts-bulajic-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: HEDGE FUND STRATEGY PERFORMANCE ACROSS FINANCIAL AND GEOPOLITICAL CRISES: EVIDENCE FROM LIQUID REPLICATION INDICES (Luka Bulajić, 2026). https://doi.org/10.55654/jfs.2026.11.21.14
- Found by: openalex (`doi:10.55654/jfs.2026.11.21.14`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it supports a testable idea: managed futures hedge crises and fail in recoveries, while merger arbitrage is steady. I implement a regime-switched rotation among liquid alternative ETFs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return weights for SPY as 0. If fewer than 252 sessions of history exist, hold 50% MNA and 50% QAI. DBMF history is short, so compute the max only over available SPY data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crisis-regime-liquid-alts-bulajic-2026 --match yes` (or `--match no --note "..."`)
