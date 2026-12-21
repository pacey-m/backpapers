# MAX Effect Long-Short on S&P 500 Stocks (South Korea Evidence) (`max-ls-sp500-nartea-2014`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Extreme returns in emerging stock markets: evidence of a MAX effect in South Korea (Gilbert V. Nartea, Ji George Wu, Hong Tao Liu, 2014). https://doi.org/10.1080/09603107.2014.884696
- Found by: openalex (`doi:10.1080/09603107.2014.884696`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The MAX effect (long low-MAX, short high-MAX stocks) can be computed from daily closes. Tested on the S&P 500 point-in-time universe as a proxy for Korean stocks.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision: use the last 22 closes to get 21 returns. Drop stocks with NaNs. Decile size = floor(n/10), at least 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review max-ls-sp500-nartea-2014 --match yes` (or `--match no --note "..."`)
