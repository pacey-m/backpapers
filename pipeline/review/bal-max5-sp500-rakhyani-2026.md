# Betting Against Lottery Stocks (MAX5) on the S&P 500 (`bal-max5-sp500-rakhyani-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: How Do Beta and Other Risk‐Based Portfolio Strategies Perform in Major Asian Markets? (Sarika Rakhyani, Sanjay Sehgal, 2026). https://doi.org/10.1002/ijfe.70329
- Found by: openalex (`doi:10.1002/ijfe.70329#betting-against-lottery-max`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/ijfe.70329)
- One of several strategies in this paper: Betting against lottery (MAX): Each month, rank S&P 500 members by their average of the 5 highest daily returns over the past month. Go long the lowest-MAX quintile and short the highest-MAX quintile, equal-weighted and dollar-neutral, rebalanced monthly. The paper finds this the most profitable risk-based strategy in India and China.
- Model: claude-opus-5-5
- Decision: replicate. The betting-against-lottery (MAX) signal needs only daily stock returns, so it can be built on point-in-time S&P 500 members. Its signal (extreme recent daily returns) differs from the beta sort used in the library's main entry for this paper.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 22 closes, up to and including the decision date, to get 21 daily returns per stock. Drop columns with any NaN in that window. Quintile cutoffs: sort by MAX5 and let n = number of eligible stocks. Long = the floor(n/5) lowest, short = the floor(n/5) highest. Break ties by ticker order so results are deterministic. The first decision needs only 22 sessions of history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bal-max5-sp500-rakhyani-2026 --match yes` (or `--match no --note "..."`)
