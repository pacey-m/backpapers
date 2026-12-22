# Momentum plus Price-Based Value Long-Short on S&P 500 Stocks (`momentum-value-combo-ls-sp500-li-2017`)

- Outcome: **failed** on 2026-12-22 (AI-generated, unverified)
- Paper: Explaining Momentum and Value Simultaneously (Jun Li, 2017). https://doi.org/10.1287/mnsc.2017.2735
- Found by: openalex (`doi:10.1287/mnsc.2017.2735`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a theory-driven model and the abstract gives no trading rule. Its core claim is that momentum profits and the value premium coexist, so a long-short combination of price-based momentum and a price-based value proxy on S&P 500 stocks is the closest testable version.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use positional offsets on each stock's close series: M = P[t-21]/P[t-252]-1; V = -(P[t-252]/P[t-504]-1). Because of the ~500-session cap, use the 500 most recent sessions if 504 are not available, adjusting offsets proportionally, and drop stocks with NaN in the window. Return an empty or flat portfolio until enough history exists.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-value-combo-ls-sp500-li-2017 --match yes` (or `--match no --note "..."`)
