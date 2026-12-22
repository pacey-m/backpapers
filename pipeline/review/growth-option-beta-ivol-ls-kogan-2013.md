# Growth-Option Proxy Long-Short (Beta and Idiosyncratic Volatility Composite) (`growth-option-beta-ivol-ls-kogan-2013`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Firm Characteristics and Stock Returns: The Role of Investment-Specific Shocks (Leonid Kogan, Dimitris Papanikolaou, 2013). https://doi.org/10.1093/rfs/hht026
- Found by: openalex (`doi:10.1093/rfs/hht026`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It says beta, idiosyncratic volatility and valuation sorts mostly proxy for growth-option exposure to investment-specific shocks. The price-only part of this is a long-short sort on beta and idiosyncratic volatility, which can be run on point-in-time S&P 500 members.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights for SP500 members only; SPY weight 0. Drop stocks with NaN returns beyond the tolerance. Use simple daily returns. If fewer than 50 valid stocks, hold no positions. Residual std uses ddof=1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review growth-option-beta-ivol-ls-kogan-2013 --match yes` (or `--match no --note "..."`)
