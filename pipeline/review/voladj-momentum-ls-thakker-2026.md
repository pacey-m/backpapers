# Volatility-Adjusted 12-Month Momentum, Long-Short on S&P 500 (`voladj-momentum-ls-thakker-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Momentum in India, Part II: Volatility-Adjusted Momentum (Dushyant Thakker, 2026). https://doi.org/10.2139/ssrn.7807058
- Found by: ssrn (`doi:10.2139/ssrn.7807058`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a 12-month momentum score divided by daily return volatility, used to rank stocks monthly. The paper's NSE universe is not available, so it is implemented on point-in-time S&P 500 members, and made long-short so it differs from the market.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only the stocks that have a full price window at the decision date. Round the number of names per side to max(1, round(0.1*N)). If a stock is missing prices inside the window, skip it.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review voladj-momentum-ls-thakker-2026 --match yes` (or `--match no --note "..."`)
