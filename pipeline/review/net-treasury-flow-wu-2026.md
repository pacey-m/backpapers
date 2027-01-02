# Net Scheduled Treasury Flow Timing (`net-treasury-flow-wu-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Can Flow Beat the Date? Date, Dose and the Month-End Treasury Rally (Austin Wu, 2026). https://doi.org/10.5281/zenodo.25699637
- Found by: openalex (`doi:10.5281/zenodo.25699637#net-scheduled-treasury-flow-timing`); text used: full text (https://zenodo.org/records/25699638/files/Can_Flow_Beat_the_Date.pdf), read in memory, references and proofs removed (4,484 characters)
- One of several strategies in this paper: Net scheduled Treasury flow timing: Hold IEF on days when net scheduled flow (index buying, Fed purchases and buybacks less auction sales; flow due in the next five days minus flow completed in the last five) is at or above the 6/7 quantile of its previous 504 days, otherwise cash; decided daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and backtests this rule, and its signal differs from the calendar entries. It needs Treasury auction sizes, bond-level debt records, Federal Reserve holdings and operations, buyback sizes and fund holdings, none of which the engine has.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.6, annual return: 0.0146, annual vol: 0.0241
- Where: Table 11, Panel A, 'Net-flow rule' column: IEF, August 2005 to December 2026, after 1 bp per one-way trade; return and Sharpe ratio are in excess of the federal funds rate.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review net-treasury-flow-wu-2026 --match yes` (or `--match no --note "..."`)
