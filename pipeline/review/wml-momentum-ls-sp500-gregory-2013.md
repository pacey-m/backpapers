# Carhart-Style Winners-Minus-Losers Momentum Factor (S&P 500 Proxy) (`wml-momentum-ls-sp500-gregory-2013`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Constructing and Testing Alternative Versions of the Fama–French and Carhart Models in the UK (Alan Gregory, Rajesh Tharyan, Angela Christidis, 2013). https://doi.org/10.1111/jbfa.12006
- Found by: openalex (`doi:10.1111/jbfa.12006`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/jbfa.12006)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract only describes UK Fama-French/Carhart factor construction, but the momentum (WML) factor is a tradable long-short rule that can be tested on point-in-time S&P 500 stocks with daily prices. This is a loose proxy because the universe is US, not UK.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip stocks with missing prices in the 253-session window. If fewer than 30 stocks qualify, hold the previous weights. Weights are recomputed from scratch each month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review wml-momentum-ls-sp500-gregory-2013 --match yes` (or `--match no --note "..."`)
