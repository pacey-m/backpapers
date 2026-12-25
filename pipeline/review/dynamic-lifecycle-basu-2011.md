# Performance-Target Switching between Stocks and Bonds (`dynamic-lifecycle-basu-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Dynamic Lifecycle Strategies for Target DateRetirement Funds (Anup K. Basu, Alistair Byrne, Michael E. Drew, 2011). https://doi.org/10.3905/jpm.2011.37.2.083
- Found by: openalex (`doi:10.3905/jpm.2011.37.2.083`); text used: abstract only (open-access PDF: HTTP 403 for https://www.pm-research.com/content/iijpormgmt/37/2/83.full.pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core idea, moving between growth and conservative assets according to whether cumulative performance is ahead of a target, can be computed from daily ETF prices. Only the abstract is available and the retirement horizon of decades must be heavily compressed, so this is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 505 SPY closes: ratio = close[-1] / close[-505]. Count sessions on the daily series, not month-ends. Return the full target weights for all three tickers at every month-end, including zeros. The signal is stateless: it does not depend on current holdings.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dynamic-lifecycle-basu-2011 --match yes` (or `--match no --note "..."`)
