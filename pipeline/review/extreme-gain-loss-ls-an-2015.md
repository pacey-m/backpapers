# Long-Short on Stocks with Extreme Unrealized Gains or Losses (`extreme-gain-loss-ls-an-2015`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Asset Pricing When Traders Sell Extreme Winners and Losers (Li An, 2015). https://doi.org/10.1093/rfs/hhv060
- Found by: openalex (`doi:10.1093/rfs/hhv060`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a long-short stock strategy based on unrealized gains and losses, which can be approximated from daily closes of S&P 500 members. The approximation is loose because the paper needs turnover-weighted cost bases.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with NaN in the 250-day window. Use the 250 most recent closes, including the current one. Decile size is floor(n/10), with a minimum of 1. Long weights sum to 1 and short weights sum to -1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review extreme-gain-loss-ls-an-2015 --match yes` (or `--match no --note "..."`)
