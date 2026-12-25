# SAD Winter Season Effect in Taiwan Stocks (`sad-winter-taiwan-ewt-wang-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Investor SAD Sentiment and Stock Returns in Taiwan (Ching-Ping Wang, Hung‐Hsi Huang, Yongwei Chen, 2012). https://doi.org/10.2753/ree1540-496x48s203
- Found by: openalex (`doi:10.2753/ree1540-496x48s203`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a season-based (SAD) effect in Taiwan stock returns, which can be implemented as a calendar rule on the Taiwan country ETF EWT, with every detail filled in as an assumption.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compare month and day only: in the season if (month==12 and day>=21) or month in (1,2) or (month==3 and day<=20). Weight is 1.0 for EWT in season, else 0. Daily rebalance; the engine handles next-session execution.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sad-winter-taiwan-ewt-wang-2012 --match yes` (or `--match no --note "..."`)
