# Walk-Forward Best-Sharpe Sector ETF Combination (`best-sharpe-sector-combo-elegbe-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Sector Building Blocks or Redundant Slices? Return, Risk, and Diversification in the Select Sector SPDR ETFs Relative to the S&P 500, 2006-2026 (Femi Elegbe, 2026). https://doi.org/10.2139/ssrn.7689185
- Found by: ssrn (`doi:10.2139/ssrn.7689185`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper is mainly a descriptive comparison of sector ETFs, but its walk-forward test implies a tradable rule: each year, pick the equal-weighted combination of 3 to 5 Select Sector SPDRs with the best trailing Sharpe ratio and hold it. That rule needs only daily ETF closes. Only the abstract is available, so every detail below is our assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Enumerate the subsets with itertools-style logic implemented in plain Python (or precompute them once); 336 candidates are cheap to score. Store the selected set in strategy state between calls. If fewer than 504 return observations are available on the first selection date, use all available returns, provided there are at least 252. Drop any NaN rows before computing returns. A December selection date is the last month-end rebalance of December. At non-December month-ends, return equal weights for the stored set.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review best-sharpe-sector-combo-elegbe-2026 --match yes` (or `--match no --note "..."`)
