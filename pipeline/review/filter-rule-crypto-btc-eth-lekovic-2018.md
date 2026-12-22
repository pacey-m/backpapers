# 10% Filter Rule on Bitcoin and Ether (long/short) (`filter-rule-crypto-btc-eth-lekovic-2018`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Evidence for and Against the Validity of Efficient Market Hypothesis (Milјan Leković, 2018). https://doi.org/10.2478/ethemes-2018-0022
- Found by: openalex (`doi:10.2478/ethemes-2018-0022#filter-rule-on-crypto`); text used: open-access PDF (https://content.sciendo.com/downloadpdf/journals/ethemes/56/3/article-p369.pdf), read in memory
- One of several strategies in this paper: Filter rule on crypto: Alexander/Fama-Blume filter rule: go long BTC-USD and ETH-USD when price rises 10% above its latest trough, then flip short when it falls 10% below its latest peak. Daily rebalancing, with positions held until the opposite signal.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper reviews the Alexander/Fama-Blume filter rule; it can be implemented from daily closes on BTC-USD and ETH-USD, a distinct market from the main entry, with the 10% threshold taken from the assignment.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 700-session window to recompute the state path from the start of the window each call, so the result is deterministic. Position changes only occur on 10% flips. Per-coin history can differ, so start each coin when it has data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review filter-rule-crypto-btc-eth-lekovic-2018 --match yes` (or `--match no --note "..."`)
