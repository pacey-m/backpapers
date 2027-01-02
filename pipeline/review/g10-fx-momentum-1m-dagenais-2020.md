# G10 One-Month Currency Momentum: Last Month's Three Winners Against Three Losers (`g10-fx-momentum-1m-dagenais-2020`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Carry Trade and Currency Momentum Strategies: At the daily frequency with the monthly and daily decision intervals (Véronique Dagenais, 2020). https://reflexion.hec.ca/docs/memoires/dagenais_veronique_m2020.pdf
- Found by: openalex (`title:the carry trade and currency momentum strategies at the daily frequency with the monthly and daily decision intervals#g10-one-month-currency-momentum`); text used: full text (https://reflexion.hec.ca/docs/memoires/dagenais_veronique_m2020.pdf), read in memory, references and proofs removed (11,504 characters)
- One of several strategies in this paper: G10 one-month currency momentum: At each month-end, rank the nine G10 currencies against the dollar on their excess return (spot move plus rate difference) over the previous month. Long the top three, short the bottom three, equal weights, held for one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The thesis defines and tests a one-month momentum sort on the nine G10 currencies against the dollar, which our daily spot rates and interest rates can reproduce. It uses a past-return signal, so it is distinct from the daily carry entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.15, annual return: 0.0131, annual vol: 0.0857
- Where: Table 8, Panel B (G10 countries), HML column: monthly currency momentum with monthly rebalancing, net of bid-ask transaction costs, log excess returns, November 1983 to May 2019. The gross figure in Table 7, Panel B is a Sharpe ratio of 0.35.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1.2, Data)
- Rule 2: found in the paper (Section 1.4.1, Momentum portfolios, monthly frequency)
- Rule 3: found in the paper (Section 1.4.1, Momentum portfolios, monthly frequency); our own choice: Annual interest-rate difference divided by 12 in place of the one-month forward discount
- Rule 4: found in the paper (Section 1.4.1, Momentum portfolios, monthly frequency)
- Rule 5: found in the paper (Section 1.4.1, Momentum portfolios, monthly frequency)

## Notes from extraction to coding
Check the sign convention of the engine's rate difference for each pair: the signal needs foreign rate minus US rate, so if the engine gives base minus quote, flip it for the five USD_XXX pairs. Take month-end observations from the history by calendar month (last available row of each month); the current decision date is this month's end. Use the rate difference as of the previous month-end, not the decision date. Rate differences are annual; convert to a fraction if the engine gives percent. If there is no previous month-end yet, or any of the nine currencies lacks a price or rate, hold zero weights (our choice). Ties are practically impossible; break them by the order of the instruments list.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review g10-fx-momentum-1m-dagenais-2020 --match yes` (or `--match no --note "..."`)
