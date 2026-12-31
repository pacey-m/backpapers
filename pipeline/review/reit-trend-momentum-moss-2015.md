# Country REIT Momentum with a Trend Filter (`reit-trend-momentum-moss-2015`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Trend Following and Momentum Strategies for Global REITs (Alex Moss, Andrew Clare, Steve Thomas, James Seaton, 2015). https://doi.org/10.1080/10835547.2015.12089969
- Found by: openalex (`doi:10.1080/10835547.2015.12089969`); text used: full text (https://openaccess.city.ac.uk/id/eprint/17845/1/global%20reits.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's combined rule needs only prices: rank 15 country REIT indices by volatility-adjusted 12-month momentum, then apply a 10-month moving-average filter. Country REIT ETFs are mostly unavailable, so it is tested on a loose proxy of US-listed country ETFs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.64, annual return: 0.1139, annual vol: 0.1335
- Where: Exhibit 5, column 'Mom Top 3' (p. 14): 12-month volatility-adjusted momentum on 15 country REIT indices with the 10-month trend overlay, 1991-2014, gross of transaction costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (REIT Strategies section, p. 12); our own choice: The ETF chosen to stand in for each country index
- Rule 2: found in the paper (REIT Strategies section, p. 13)
- Rule 3: found in the paper (REIT Strategies section, pp. 12-13); our own choice: Volatility measured as the standard deviation of 12 monthly returns
- Rule 4: found in the paper (REIT Strategies section, p. 13, Exhibit 4); our own choice: Using Top 3 rather than Top 5
- Rule 5: found in the paper (Trend Following Portfolios section, p. 9)
- Rule 6: found in the paper (Discussion of Exhibit 5, p. 14); our own choice: BIL as the Treasury bill instrument

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules leave a filtered-out third in cash earning nothing. The paper puts that allocation into US Treasury Bills. T-bill ETFs such as BIL or SHV are available, so this change isn't forced. Each downtrending selected slot should be held in a T-bill ETF. (the paper: "20% in the Top 5 strategy) is invested in to Treasury Bills.")

## Notes from extraction to coding
Take the last close of each calendar month from the history; the decision date is itself the current month-end. BIL is excluded from the ranking. If a country fund's price is missing or V is zero, leave it out of the ranking. Break ties by the order of the universe list. If fewer than 3 funds can be ranked, select those available at 1/3 each and put the unfilled slots in BIL. Return the full weight vector every month, with zeros for funds not held. Weights sum to 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review reit-trend-momentum-moss-2015 --match yes` (or `--match no --note "..."`)
