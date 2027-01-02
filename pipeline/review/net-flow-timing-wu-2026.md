# Net Scheduled Treasury Flow Timing of 7-10 Year Treasuries (`net-flow-timing-wu-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Can Flow Beat the Date? Date, Dose and the Month-End Treasury Rally (Austin Wu, 2026). https://doi.org/10.5281/zenodo.25699637
- Found by: openalex (`doi:10.5281/zenodo.25699637#net-scheduled-flow-timing-of-ief`); text used: full text (https://zenodo.org/records/25699638/files/Can_Flow_Beat_the_Date.pdf), read in memory, references and proofs removed (4,484 characters)
- One of several strategies in this paper: Net scheduled flow timing of IEF: Hold IEF on days when a signal of scheduled Treasury flows (index buying and other official purchases net of auction supply) is above its threshold, otherwise cash, checked daily. It needs auction sizes, index duration extensions and Federal Reserve purchase data.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors state and backtest this net-flow rule, but its signal is built from Treasury auction sizes, bond-level debt records, Federal Reserve holdings and purchases, buybacks and fund holdings, which the engine does not have. A price or calendar substitute would be a different strategy, mostly the calendar rule already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.6, annual return: 0.0146, annual vol: 0.0241
- Where: Table 11, Panel A, 'Net-flow rule' column: IEF, August 2005 to December 2026, after 1 bp per one-way trade, return in excess of the federal funds rate.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review net-flow-timing-wu-2026 --match yes` (or `--match no --note "..."`)
