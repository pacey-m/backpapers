# Transitory Idiosyncratic Volatility Long-Short (S&P 500) (`transitory-ivol-ls-sp500-detzel-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: Two Idiosyncratic Volatility Puzzles (Andrew L. Detzel, 2026). https://doi.org/10.2139/ssrn.7731819
- Found by: ssrn (`doi:10.2139/ssrn.7731819`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The transitory IVOL component (realized idiosyncratic volatility minus a forecast of next month's IVOL) needs only daily stock and market prices, so a long-short sort among S&P 500 members can test it. The expected-IVOL-by-mispricing effect needs accounting-based mispricing scores, so it is listed separately.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 294 sessions of the window (14 × 21). Drop stocks with any missing return in those sessions, or more than 2 missing, and compute residual std on the available days. Skip SPY when ranking. If fewer than 50 eligible stocks remain, or the cross-sectional regression fails, return all-zero weights. Quintile cutoffs: sort by T, take floor(N/5) names at each end. Trim nothing, but drop stocks with non-finite T. First decision: wait until 294 sessions of history exist.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review transitory-ivol-ls-sp500-detzel-2026 --match yes` (or `--match no --note "..."`)
