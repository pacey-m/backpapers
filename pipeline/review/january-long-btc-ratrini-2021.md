# January-Only Long Bitcoin (`january-long-btc-ratrini-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: January Effect di Indonesia Periode 2017 – 2019 (Gusti Ayu Ratrini, I Wayan Suartana, 2021). https://doi.org/10.24843/eja.2021.v31.i03.p18
- Found by: openalex (`doi:10.24843/eja.2021.v31.i03.p18#january-long-bitcoin`); text used: open-access PDF (https://ojs.unud.ac.id/index.php/akuntansi/article/download/65444/38884), read in memory
- One of several strategies in this paper: January long Bitcoin: Hold BTC-USD only from the last UTC day of December to the last day of January and stay in cash otherwise; monthly rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's January effect can be tested as a calendar rule on Bitcoin with free daily data. It is a different asset and signal family from the main entry, which covers Indonesian stocks, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Crypto calendar: the monthly decision date is the last UTC calendar day of each month. Return weight 1.0 for BTC-USD when the decision date falls in December, otherwise 0.0. A single-month January hold means a long position is opened on 31 Dec and closed on 31 Jan decisions. BTC-USD data from 2014 is sufficient, so there is no warm-up.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-long-btc-ratrini-2021 --match yes` (or `--match no --note "..."`)
