# Beta-Hedged Low-Volatility S&P 500 Stocks (`lowvol-hedged-concentrated-mergner-2026`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Low-volatility Investing in a Concentrated Market: The Shortfall since 2019 and the Limits of Diversification under Benchmark Constraints (Sascha Mergner, 2026). https://doi.org/10.2139/ssrn.7804158
- Found by: ssrn (`doi:10.2139/ssrn.7804158`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it studies low-volatility/low-beta US stocks against the cap-weighted market. That can be implemented from prices as a beta-hedged long-short, which differs from the market more than a long-only version would.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip stocks with missing data in the 252-session window. Gross exposure is at most 2, so no scaling is needed. If the beta estimate is NaN, use a SPY weight of -0.8. The SPY return series for the beta regression comes from the SPY column provided alongside the members.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lowvol-hedged-concentrated-mergner-2026 --match yes` (or `--match no --note "..."`)
