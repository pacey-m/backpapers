# Bitcoin Timing with Miners' Revenue (`btc-miners-revenue-spohn-2018`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Bitcoin Poison? Anecdotal Evidence from Bitcoin Miners Revenue (David Spohn, 2018). https://doi.org/10.11114/aef.v5i4.3327
- Found by: openalex (`doi:10.11114/aef.v5i4.3327`); text used: full text (https://redfame.com/journal/index.php/aef/article/download/3327/3561), read in memory, references and proofs removed (4,062 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and tests a daily Bitcoin buy/sell rule, but its only signal is Bitcoin miners' revenue, an on-chain series from blockchain.info that our data do not include. A proxy built from price or volume would be a different strategy.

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
      `python -m pipeline review btc-miners-revenue-spohn-2018 --match yes` (or `--match no --note "..."`)
