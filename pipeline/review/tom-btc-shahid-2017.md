# Turn-of-the-Month Effect on Bitcoin (from KSE-100 calendar anomalies) (`tom-btc-shahid-2017`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Behavior of Calendar Anomalies, Market Conditions and Adaptive Market Hypothesis: Evidence from Pakistan Stock Exchange (Muhammad Naeem Shahid, Abdul Sufwan Sattar, 2017). https://jes.ac.pk/index.php/jes/article/view/316
- Found by: openalex (`title:behavior of calendar anomalies market conditions and adaptive market hypothesis evidence from pakistan stock exchange`); text used: open-access PDF (https://jes.ac.pk/index.php/jes/article/download/316/316), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper tests five calendar effects on the KSE-100 index. The turn-of-month effect has a clear, price-only rule and is the strongest result in Table 2 (t=3.53). KSE-100 is not tradable here, so I test it on BTC-USD, a different market from the existing turn-of-month entries.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports mean-return differences and GARCH dummy coefficients only (TOM mean 0.189% vs 0.018% per day on KSE-100, Table 2), not a Sharpe ratio.

## Notes from extraction to coding
Use the calendar day of each decision date (UTC session date). Second-to-last day = month length minus 1. Weight is 1.0 on days {len-1, len, 1, 2} of the month, else 0. Months always have at least 28 days, so the windows do not overlap.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-btc-shahid-2017 --match yes` (or `--match no --note "..."`)
