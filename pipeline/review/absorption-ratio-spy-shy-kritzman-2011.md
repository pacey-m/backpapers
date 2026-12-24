# Absorption Ratio Systemic-Risk Switch (Equity vs Treasuries) (`absorption-ratio-spy-shy-kritzman-2011`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Principal Components as a Measure of Systemic Risk (Mark P. Kritzman, Yuanzhen Li, Sébastien Page, Roberto Rigobon B C, 2011). https://doi.org/10.3905/jpm.2011.37.4.112
- Found by: openalex (`doi:10.3905/jpm.2011.37.4.112`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The absorption ratio (share of variance explained by the top eigenvectors of asset returns) can be computed from daily ETF prices, and the paper's use as a risk signal suggests a de-risking rule. Implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the correlation (or covariance) matrix with numpy eigvalsh. Window of 500 sessions for the daily AR series is limited by the 700-session history: the 250-day AR history plus a 500-day window needs 750 sessions, so use a shorter rolling window (e.g. 250 for each AR, with at least 250 AR values or whatever is available, minimum 60 values). Keep state of the previous position; initial position SPY.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review absorption-ratio-spy-shy-kritzman-2011 --match yes` (or `--match no --note "..."`)
