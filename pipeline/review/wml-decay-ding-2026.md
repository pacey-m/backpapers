# Winners-Minus-Losers Stock Momentum (Post-Publication Factor Replication) (`wml-decay-ding-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: Post-Publication Decay of Classic Asset-Pricing Factors: An Updated International Replication through 2026 (铭扬 丁, 2026). https://doi.org/10.5281/zenodo.24852975
- Found by: openalex (`doi:10.5281/zenodo.24852975`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper re-tests the canonical long-short factors. Its WML (winners-minus-losers) momentum factor can be built from daily prices of point-in-time S&P 500 members. SMB, HML, RMW and CMA need market caps or accounting data, and the emerging-market stock universe is not available. Only the abstract is available, so the details below are standard Fama-French/Carhart choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify month-ends from the trading calendar in the price window (the last session of each calendar month). The current decision date is month-end m. P(m-1) is the close on the previous month-end, and P(m-12) is the close on the month-end 12 months back; this needs about 13 month-ends, roughly 260 sessions, of history. If there is not enough history at the first decisions, return all-zero weights. Number in each leg: n = max(1, floor(0.3 * N)), where N is the number of stocks with valid scores. Break ties in the ranking by ticker so results are deterministic. Make sure no stock is in both legs (guaranteed when N >= 2). Members dropped from the index between rebalances keep their weights until the next month-end, and the engine handles delistings.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review wml-decay-ding-2026 --match yes` (or `--match no --note "..."`)
