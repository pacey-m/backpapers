# Correlation-Regime Diversification Switch (`correlation-regime-diversification-singh-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: What Didn't Work: An Autopsy of 34 Systematic Trading Strategies (Kartikeya Singh, 2026). https://doi.org/10.2139/ssrn.7788018
- Found by: ssrn (`doi:10.2139/ssrn.7788018`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes the best surviving idea as a correlation-regime switch for diversification, which can be approximated with ETF daily prices. This is a low-confidence implementation from the abstract alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need at least 60+252 sessions of returns to compute the median threshold. Before enough history exists, return all-zero weights (cash). Use pairwise correlation of simple returns, ignoring NaNs. Tickers with shorter history should be handled by requiring all 7 to have data (all have since before 2016).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review correlation-regime-diversification-singh-2026 --match yes` (or `--match no --note "..."`)
