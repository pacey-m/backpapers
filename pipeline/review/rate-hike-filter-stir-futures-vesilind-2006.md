# Long 3-Month Rate Futures Except After Central-Bank Hikes (`rate-hike-filter-stir-futures-vesilind-2006`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: The profitability of simple trading strategies exploiting the forward premium bias in foreign exchange markets and the time premium in yield curves (Andres Vesilind, 2006). https://doi.org/10.23656/25045520/42006/0090
- Found by: openalex (`doi:10.23656/25045520/42006/0090#policy-rate-filtered-long-3-month-interest-rate-futures`); text used: full text (https://haldus.eestipank.ee/sites/default/files/publication/en/WorkingPapers/2006/_wp_406.pdf), read in memory, references and proofs removed (3,470 characters)
- One of several strategies in this paper: Policy-rate-filtered long 3-month interest rate futures: Hold long the third 3-month interest rate futures contract in the US, euro area, UK, Canada and Australia, removing a market's position for the next month if its central-bank base rate was raised during the previous month. Monthly rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The filter runs on each central bank's base rate, which the engine cannot read for a futures or ETF universe, and a market yield used in its place would be a different signal. Four of the five futures markets (euro area, UK, Canada, Australia) are also unavailable.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.68, annual return: None, annual vol: None
- Where: Section 3.3.2 text (referring to Table 8): portfolio of 3rd 3-month interest rate futures with the base interest rate filter, Sharpe ratio 0.68 and profit factor 1.68, test period 1993 to mid-2006.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rate-hike-filter-stir-futures-vesilind-2006 --match yes` (or `--match no --note "..."`)
