# Country ETF Market Breadth Long-Short (`country-breadth-ls-etf-zaremba-2019`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Herding for Profits: Market Breadth and the Cross-Section of Global Equity Returns (Adam Zaremba, Adam Szyszka, Andreas Karathanasopoulos, Mateusz Mikutowski, 2019). https://doi.org/10.1016/j.econmod.2020.04.006
- Found by: openalex (`doi:10.1016/j.econmod.2020.04.006#country-etf-breadth-long-short`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0264999319312982/pdf)
- One of several strategies in this paper: Country ETF breadth long-short: Monthly, rank about 20 country ETFs (EWJ, EWG, EWU, EWC, EWA, EWH, EWS, EWY, EWT, EWZ, EWW, EWP, EWI, EWQ, EWL, EWD, EWN, INDA, EZA, TUR) by share of up days minus share of down days over the past 21 sessions; long the top third and short the bottom third, equal weight.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's market-breadth signal (share of up days minus share of down days) can be computed from daily closes of country ETFs. This long-short cross-country version differs from the main market-timing entry, so it is built as its own strategy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use simple daily returns from adjusted closes. The window is exactly the last 21 returns, which needs 22 closes. If fewer than 6 ETFs have valid scores, hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review country-breadth-ls-etf-zaremba-2019 --match yes` (or `--match no --note "..."`)
