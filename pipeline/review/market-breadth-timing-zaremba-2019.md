# Market Breadth Timing of the S&P 500 (`market-breadth-timing-zaremba-2019`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Herding for Profits: Market Breadth and the Cross-Section of Global Equity Returns (Adam Zaremba, Adam Szyszka, Andreas Karathanasopoulos, Mateusz Mikutowski, 2019). https://doi.org/10.1016/j.econmod.2020.04.006
- Found by: openalex (`doi:10.1016/j.econmod.2020.04.006`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0264999319312982/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's breadth measure (rising minus falling stocks within a portfolio) can be computed from daily closes of S&P 500 members, and the paper says it can be used for market timing. Only the abstract was available, so details are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Breadth uses the sign of each stock's trailing 21-session return, computed as a vectorised price/price.shift(21)-1 on the member price matrix. Ignore NaN columns. If fewer than 100 valid stocks or too little history, hold 0. Compare the current breadth with the median of earlier values only (exclude the current one).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review market-breadth-timing-zaremba-2019 --match yes` (or `--match no --note "..."`)
