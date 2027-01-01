# Betting Against Beta in Currency and Commodity Futures (`bab-asset-class-futures-frazzini-2013`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Betting against beta (Andrea Frazzini, Lasse Heje Pedersen, 2014). https://doi.org/10.1016/j.jfineco.2013.10.005
- Found by: openalex (`doi:10.1016/j.jfineco.2013.10.005#bab-across-asset-class-futures`); text used: full text (https://doi.org/10.3386/w16601), read in memory, references and proofs removed (13,800 characters)
- One of several strategies in this paper: BAB across asset-class futures: Rank futures (equity indices, Treasuries, energy, metals, grains, currencies) by shrunk beta to a global risk-weighted basket. Go long low beta and short high beta, with each leg scaled to the same beta. Monthly rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's own futures version is its 'All Futures' combination of separate betting-against-beta factors at equal risk. The currency and commodity factors can be built from our CME futures; the international equity-index and government-bond factors cannot, because only their US market is available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.62, annual return: None, annual vol: 0.0902
- Where: Table IX, panel A, row 'All Futures' (equity indices, country bonds, FX and commodities at equal risk, 1965-2009), working-paper version. Our test uses only the FX and commodity factors; the paper reports those separately at Sharpe 0.31 and 0.22.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table IX caption); our own choice: Leaving out the equity-index and country-bond groups, which our data cannot supply
- Rule 2: found in the paper (Section II, Constructing Betting-Against-Beta Factors); our own choice: Rebalancing on the last session of the month
- Rule 3: found in the paper (Section II, Data); our own choice: Fixed 2017 GDP weights and a 252-session volatility window for the commodity benchmark
- Rule 4: found in the paper (Section II, Estimating Betas)
- Rule 5: found in the paper (Section II, Estimating Betas)
- Rule 6: found in the paper (Section II, Constructing Betting-Against-Beta Factors); our own choice: The exact formula for the rank weights
- Rule 7: found in the paper (Section II, Constructing Betting-Against-Beta Factors)
- Rule 8: found in the paper (Section III, Equity indexes, country bond indexes, FX and commodities); our own choice: Monthly returns, the shorter window forced by the engine and the 12-month minimum
- Rule 9: found in the paper (Table IX caption); our own choice: Treatment of a group that cannot be computed
- Rule 10: our own choice: The whole rule: cap of 2 on gross exposure

## Notes from extraction to coding
Universe columns are the 28 futures. Build returns with pct_change without forward-filling across long gaps. For each regression, drop rows where the market or any of the six benchmark terms is missing, then require at least 200 rows within the last 252 sessions. Solve with numpy least squares. A benchmark day uses only the markets with a return that day, with weights renormalised.

Rank ties can use average ranks. A group needs at least 4 eligible markets. If either portfolio's beta is 0.1 or less, treat that group as not computable for that month.

For volatility scaling, find the earlier month-end sessions inside the price window that have enough history for betas. Form the group weights at each using only data up to that date. The month's factor return is the sum of weight x (close at next month-end / close at formation - 1). Volatility is the sample standard deviation of these monthly returns x sqrt(12). Use at most 36 and at least 12. With about 700 sessions, roughly 20 are available.

The final weight of a market is 0.5 x group leverage x its position from rule 7. Apply the gross cap of 2 last. Markets without data get weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bab-asset-class-futures-frazzini-2013 --match yes` (or `--match no --note "..."`)
