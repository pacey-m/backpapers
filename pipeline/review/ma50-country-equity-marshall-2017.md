# 50-Day Moving Average Rule on Ten Developed Country Equity Markets (`ma50-country-equity-marshall-2017`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Time series momentum and moving average trading rules (Ben R. Marshall, Nhut H. Nguyen, Nuttawat Visaltanachoti, 2017). https://doi.org/10.1080/14697688.2016.1205209
- Found by: openalex (`doi:10.1080/14697688.2016.1205209#50-day-moving-average-rule-on-country-equity-markets`); text used: full text (https://figshare.com/articles/journal_contribution/Time_series_momentum_and_moving_average_trading_rules/29026703/1/files/54424703.pdf), read in memory, references and proofs removed (5,334 characters)
- One of several strategies in this paper: 50-Day Moving Average Rule on Country Equity Markets: The authors' international test: hold each national equity market of Australia, Canada, France, Germany, Italy, Japan, the Netherlands, Sweden, Switzerland and the UK only while it is above its 50-day moving average, otherwise Treasury bills, checked daily (iShares country ETFs EWA, EWC, EWQ, EWG, EWI, EWJ, EWN, EWD, EWL and EWU as stand-ins).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests its 50-day moving average rule on ten national equity markets and reports the returns. Country ETFs and Yahoo's local-currency indices allow it to be copied, and it trades different markets from the US size-segment entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.81, annual return: 0.133, annual vol: None
- Where: Table 7, column 'MSCI World x US', MA rule, 50-day look-back, long-only, 1973-2013: Panel E Sharpe ratio and Panel C raw mean return. This is the rule on one aggregate ex-US index, not our equal-weighted ten-country portfolio. The single-country MA Sharpe ratios in Panel E range from 0.20 (UK) to 0.78 (Sweden).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Trading Rules and Data); our own choice: Equal 10% slices combined into one portfolio, and the choice of ETF and local index ticker for each country.
- Rule 2: found in the paper (Section 4.2, International Results); our own choice: Yahoo headline indices stand in for the Datastream indices.
- Rule 3: found in the paper (Section 2, Trading Rules and Data); our own choice: BIL as the Treasury bill holding for all countries.
- Rule 4: found in the paper (Section 2, Trading Rules and Data); our own choice: Resetting slices to equal weights only when a signal changes.

## Notes from extraction to coding
Compute each average from the last 50 non-missing values of the index series up to the decision date, so local holidays do not break the window. If the engine has already forward-filled them, use the filled series as it is. The latest close is the last non-missing value.

If an index has fewer than 50 values, or none in the last 10 sessions, treat the country as having no buy signal, so its slice goes to BIL.

For the change test, compute the ten signals both for the decision date and for the previous session from the price history, and return 'no change' when they are identical. Always send full targets when no positions are held yet.

BIL's weight is 0.10 times the number of countries without a buy signal. All index tickers always get weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma50-country-equity-marshall-2017 --match yes` (or `--match no --note "..."`)
