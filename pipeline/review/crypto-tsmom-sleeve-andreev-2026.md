# Crypto Majors 30-Day Time-Series Momentum Sleeve (`crypto-tsmom-sleeve-andreev-2026`)

- Outcome: **published** on 2026-12-13 (AI-generated, unverified)
- Paper: Anatomy of a Trend Sleeve's Drawdown (Maksim Aleksandrovich Andreev, Joseph Howden, 2026). https://doi.org/10.2139/ssrn.7718839
- Found by: ssrn (`doi:10.2139/ssrn.7718839`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The sleeve's core rule needs only daily crypto closes: hold each major coin while its trailing 30-day return is positive and hold cash otherwise. The engine supports this directly. Only the abstract is available, so the universe, the sizing details and the overlay are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The lookback is 30 calendar days on the crypto calendar, i.e. 30 rows back: close[t] / close[t-30] - 1. If a coin lacks 31 valid closes or has NaN prices, set its weight to 0. Weights are always 0.2 or 0 per coin. Return the full target vector every day; the engine handles drift. To limit cost from tiny drift rebalances, you may return 'no change' when the set of 'on' coins is unchanged from the previous day. Do this only if the engine's no-change semantics leave the positions untouched; otherwise rebalance to the exact targets daily.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crypto-tsmom-sleeve-andreev-2026 --match yes` (or `--match no --note "..."`)
