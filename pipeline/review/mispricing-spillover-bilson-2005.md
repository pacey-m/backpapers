# Cross-Market Spillover of Index Futures Mispricing (`mispricing-spillover-bilson-2005`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: The International Transmission of Arbitrage Information Across Futures Markets (Chris M. Bilson, Tim Brailsford, Twm Evans, 2005). https://doi.org/10.1111/j.0306-686x.2005.00619.x
- Found by: openalex (`doi:10.1111/j.0306-686x.2005.00619.x`); text used: full text (https://openresearch-repository.anu.edu.au/server/api/core/bitstreams/bae8b446-5a35-4de7-88a7-6eb18e1f97e0/content), read in memory, references and proofs removed (6,410 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests a trading rule, but it needs daily cost-of-carry mispricing for Australian SPI, UK FTSE 100 and US S&P 500 index futures. The Australian and UK futures are not available, and the back-adjusted US futures series cannot be compared in level with the spot index.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review mispricing-spillover-bilson-2005 --match yes` (or `--match no --note "..."`)
