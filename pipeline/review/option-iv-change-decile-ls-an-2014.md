# Long-Short Deciles on Changes in Stock Option Implied Volatility (`option-iv-change-decile-ls-an-2014`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: The Joint Cross Section of Stocks and Options (Byeong-Je An, Andrew Ang, Turan G. Bali, Nusret Cakici, 2014). https://doi.org/10.1111/jofi.12181
- Found by: openalex (`doi:10.1111/jofi.12181`); text used: abstract only (open-access PDF: HTTP 403 for https://www.nber.org/papers/w19590.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is the one-month change in each stock's call and put implied volatilities, which comes from option price data. No free daily price series carries it, and a stock-return proxy would be a different strategy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review option-iv-change-decile-ls-an-2014 --match yes` (or `--match no --note "..."`)
