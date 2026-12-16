# Dollar Shock and Foreign-Exposure Spread in Europe (`dollar-shock-exposure-spread-rifat-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: Dollar Appreciation, Global Financial Stress, and Foreign Revenue Exposure: Evidence from EURO STOXX 50 Firms (Mohammad Ali Rifat, 2026). https://doi.org/10.2139/ssrn.7691898
- Found by: ssrn (`doi:10.2139/ssrn.7691898`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. From the abstract alone, the idea is that dollar appreciation hurts European firms with low foreign revenue exposure more than exporters. This can be tested as a dollar-trend-conditioned long-short spread between a multinational-heavy and a domestic-heavy European country ETF, but only as a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are ordered [EWU, EWI, UUP]. On weeks where the signal is zero or NaN, return all zeros. The rule has no stateful holding logic.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dollar-shock-exposure-spread-rifat-2026 --match yes` (or `--match no --note "..."`)
