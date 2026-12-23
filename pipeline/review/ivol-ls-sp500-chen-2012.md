# Idiosyncratic Volatility Long-Short on S&P 500 Stocks (`ivol-ls-sp500-chen-2012`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Does Idiosyncratic Volatility Proxy for Risk Exposure? (Zhanhui Chen, Ralitsa Petkova, 2012). https://doi.org/10.1093/rfs/hhs084
- Found by: openalex (`doi:10.1093/rfs/hhs084`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's core idea is the idiosyncratic-volatility sort of Ang et al., where low-IVOL stocks outperform high-IVOL stocks. That can be tested long-short on S&P 500 members with daily prices, using market-model residual volatility in place of FF3 residuals. The variance-innovation factor itself is not tradable from the abstract.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only stocks with no missing closes in the 21-return window. Quintile size = floor(0.2*N), at least 1. SPY returns are aligned by date with the stock returns. Drop SPY from the ranking set. Take the last session of each month as the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ivol-ls-sp500-chen-2012 --match yes` (or `--match no --note "..."`)
