# Commodity Futures Same-Calendar-Month Seasonality (Long-Short) (`commodity-same-month-seasonality-keloharju-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Return Seasonalities (Matti Keloharju, Juhani T. Linnainmaa, Peter Mikael Nyberg, 2016). https://doi.org/10.1111/jofi.12398
- Found by: openalex (`doi:10.1111/jofi.12398#commodity-futures-same-month-seasonality`); text used: full text (https://www.nber.org/papers/w20815.pdf), read in memory, references and proofs removed (6,511 characters)
- One of several strategies in this paper: Commodity futures same-month seasonality: Each month, long the commodity futures (energy, metals, grains, livestock) with the highest average same-calendar-month return in past years and short the lowest, equal weighted, monthly rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms and reports its own long-short commodity futures portfolio based on average same-calendar-month returns (Section 5.4.3 and Table 8, Panel C). The signal needs only futures prices, and 19 of the paper's 24 markets are available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.4.3 and footnote 19); our own choice: 19 of the 24 markets, CME contracts and front-contract series
- Rule 2: found in the paper (Table 8 caption, Panel C); our own choice: Decision on the last session of the month and execution at the next close
- Rule 3: found in the paper (Section 4.1)
- Rule 4: found in the paper (Section 4.1)
- Rule 5: found in the paper (Section 5.4.3)
- Rule 6: found in the paper (Table 8 caption, Panel C); our own choice: Applying the switch as a threshold of 15 eligible commodities, and cash below 4
- Rule 7: found in the paper (Section 5.4.3); our own choice: Equal weights within each side and 100% notional per side

## Notes from extraction to coding
Month-end price = last available close in each calendar month. The decision date is the month's last session, so the month just ended counts as complete. Do not compute a return for a partial first month of data, and do not forward-fill across missing months. Demean over all universe members with a return in that month, including ones not yet eligible. The score uses only years y with year(target month) - 20 <= y < year(target month); the target month is the decision month plus one, wrapping December to January of the next year. A commodity with no observation in month m, or no price on the decision date, is not eligible. Break ties by the order of the instrument list. The 60-return requirement means the first positions appear around early 2017. Return a full weight vector at every month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-same-month-seasonality-keloharju-2016 --match yes` (or `--match no --note "..."`)
