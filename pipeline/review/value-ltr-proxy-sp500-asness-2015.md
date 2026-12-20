# Systematic Value via Long-Term Reversal Proxy, S&P 500 Long-Short (`value-ltr-proxy-sp500-asness-2015`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Fact, Fiction, and Value Investing (Clifford S. Asness, Andrea Frazzini, Ronen Israel, Tobias J. Moskowitz, 2015). https://doi.org/10.3905/jpm.2015.42.1.034
- Found by: openalex (`doi:10.3905/jpm.2015.42.1.034`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a diversified systematic value factor (long cheap, short expensive). Since no accounting data is available, I test a price-only proxy: long-term reversal as a value signal, long-short on point-in-time S&P 500 stocks.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The window needs about 480 sessions of history, and the engine caps the index universe at about 500, so drop stocks with NaN at t-480 or t-21. If fewer than 50 stocks qualify, return all zeros. Use int(n*0.2) names per leg.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review value-ltr-proxy-sp500-asness-2015 --match yes` (or `--match no --note "..."`)
