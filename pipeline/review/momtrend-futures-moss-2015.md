# Volatility-Adjusted Momentum with a Trend Filter on Cross-Asset Futures (`momtrend-futures-moss-2015`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Trend Following and Momentum Strategies for Global REITs (Alex Moss, Andrew Clare, Steve Thomas, James Seaton, 2015). https://doi.org/10.1080/10835547.2015.12089969
- Found by: openalex (`doi:10.1080/10835547.2015.12089969#momentum-with-trend-filter-on-cross-asset-futures`); text used: full text (https://openaccess.city.ac.uk/id/eprint/17845/1/global%20reits.pdf), read in memory
- One of several strategies in this paper: Momentum with trend filter on cross-asset futures: The same rule applied outside real estate: monthly, rank equity-index, Treasury, energy, metal, grain, livestock and currency futures (for example ES=F, ZN=F, CL=F, GC=F, ZC=F, LE=F, 6E=F) by 12-month return divided by volatility. Hold the top 3 in equal thirds, each only while above its 10-month moving average.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a volatility-adjusted 12-month momentum Top 3 portfolio with a 10-month moving-average trend overlay (Exhibit 5). It needs only prices, so the authors' rule can be applied unchanged to cross-asset futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.64, annual return: 0.1139, annual vol: 0.1335
- Where: Exhibit 5, column 'Mom Top 3' (12-month volatility-adjusted momentum with trend overlay) on 15 country REIT indices, 1991-2014, before transaction costs; not a futures result.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The whole futures universe; the paper uses 15 country REIT indices.
- Rule 2: found in the paper (REIT Strategies, momentum paragraph, pp. 12-13)
- Rule 3: found in the paper (REIT Strategies, momentum paragraph, pp. 12-13); our own choice: Volatility estimated as the sample standard deviation of 12 monthly returns.
- Rule 4: found in the paper (Discussion of Exhibit 4, p. 13)
- Rule 5: found in the paper (Discussion of Exhibit 5, p. 14); our own choice: The 10-month average includes the current month-end.
- Rule 6: found in the paper (Discussion of Exhibit 5, p. 14)

## Notes from extraction to coding
Build month-end closes from the daily history by taking the last available close of each calendar month, with the decision date's close as the current month. A market needs 13 valid month-end closes to be ranked; skip it if any are missing or if the volatility is zero. If fewer than 3 markets are eligible, each selected one still gets only 1/3. Break ties by the order of the instruments list. Because the prices are back-adjusted, compute returns as price ratios, as the engine intends. Every month-end call returns a full weight set, with zeros for unselected markets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momtrend-futures-moss-2015 --match yes` (or `--match no --note "..."`)
