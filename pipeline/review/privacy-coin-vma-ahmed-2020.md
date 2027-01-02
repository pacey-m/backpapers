# 20-Day Moving Average Timing on Privacy Coins (`privacy-coin-vma-ahmed-2020`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Profitability of technical trading rules among cryptocurrencies with privacy function (Shaker Ahmed, Klaus Grobys, Niranjan Sapkota, 2020). https://doi.org/10.1016/j.frl.2020.101495
- Found by: openalex (`doi:10.1016/j.frl.2020.101495`); text used: full text (https://osuva.uwasa.fi/server/api/core/bitstreams/1655ff2c-b83f-4d98-b737-2dbf539e2c4a/content), read in memory, references and proofs removed (2,347 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a long-or-cash moving-average rule on ten privacy coins and an equal-weighted average across them. The signal needs only daily prices; we build it on the six coins with usable free price history.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0292, annual vol: None
- Where: Table A.4, Panel B (log of price), strategy (1, 20), column '10 coins' (all ten coins, not our six): average daily return annualised with 365 days, 2016-2018, before trading costs. The paper reports no Sharpe ratio or volatility.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1 Data); our own choice: Leaving out Prime-XI, DigitalNote, Aeon and Stealth for lack of data
- Rule 2: found in the paper (Section 3, robustness paragraph (method in Section 2.2)); our own choice: Including the current day in the 20-day average; choosing the 20-day window among the five tested
- Rule 3: found in the paper (Section 2.2)
- Rule 4: found in the paper (Section 4 Concluding remarks); our own choice: Handling of coins with missing data
- Rule 5: found in the paper (Section 2.2, footnote 3)

## Notes from extraction to coding
Daily crypto calendar (every UTC day). For each coin, take its valid (non-NaN, positive) closes up to and including the decision date. The coin is eligible only if it has a valid close on the decision date and at least 20 valid closes; use the last 20 valid closes, including today's, for the mean of logs. N = number of eligible coins that day; weight = 1/N if ln(close_t) > mean, else 0. Ineligible coins get weight 0. Return the full target weights every day (equal slices are restored daily, matching the paper's equal-weighted average of coin returns). If no coin is eligible, all weights are 0. The signal is a state, not a crossing event, so the first decision simply applies the comparison. Do not add outlier filters. If a ticker is absent from the data altogether, treat it as ineligible rather than failing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review privacy-coin-vma-ahmed-2020 --match yes` (or `--match no --note "..."`)
