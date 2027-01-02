# Cointegration Trade in Corn, Soybeans and Wheat Futures (`coint-grains-arendarski-2012`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Cointegration Based Trading Strategy For Soft Commodities Market (Piotr Arendarski, Łukasz Postek, 2012). http://www.wne.uw.edu.pl/inf/wyd/WP/WNE_WP68.pdf
- Found by: openalex (`title:cointegration based trading strategy for soft commodities market`); text used: full text (https://www.wne.uw.edu.pl/inf/wyd/WP/WNE_WP68.pdf), read in memory, references and proofs removed (1,616 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a weekly cointegration trade on corn, soybean and wheat futures, and all three markets are available. It is a loose copy because the long estimation sample and the authors' price series cannot be reproduced.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 7.2, annual return: 0.18, annual vol: 0.018
- Where: Table 6, out-of-sample test sample, 'weighted' strategy (read as the third column, following the order in the Figure 3 legend, because the table header is garbled in the text): mean annual net return 18.0%, annual st. dev. 1.80%, Sharpe 7.2. The figures look implausibly high and are not obviously consistent with one another.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data and methodology)
- Rule 2: found in the paper (Section 2 and Section 3 (lag selection and Table 3)); our own choice: The estimation window from the start of the data to the end of 2023, shorter than 1500 weeks because of the available history
- Rule 3: found in the paper (Section 4, Analysis of trading rule); our own choice: The intercept is set to give a zero mean gap in the estimation window
- Rule 4: found in the paper (Section 4, Analysis of trading rule); our own choice: The four-week cycle starts at the last weekly close of 2023
- Rule 5: found in the paper (Section 4, Analysis of trading rule); our own choice: Log returns
- Rule 6: found in the paper (Section 4, Analysis of trading rule); our own choice: The mirrored trade for a negative gap, no position at zero, and weight 1 equal to 100% of NAV
- Rule 7: found in the paper (Section 4, Analysis of trading rule)
- Rule 8: found in the paper (Section 4, Table 5); our own choice: Netting of the wheat legs and proportional scaling to a gross exposure of 2

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules end estimation in 2017, far short of the paper's 1500 weeks, although more data exists. They also assume prices from 2012, but data starts in 2015. Estimate from the first 2015 week through end-2023, keeping three backtest years (2024-2026), and make the first decision in 2024. (the paper: "We set the first 1500 observations as an estimation sample")

## Notes from extraction to coding
Request all available history (expanding window). Build the weekly series from the last session of each week, keeping only weeks where all three prices exist.

The first decision date is 2023-12-29. Make the backtest start there (declare the required history accordingly, based on what the data actually holds), so that 2018-2023 is not recorded as years of flat cash. Before that date, return zero weights.

Re-run the estimation on each decision call using only weekly rows dated on or before 2023-12-29. It is deterministic, and recomputing it makes the intercept invariant to any rescaling of the back-adjusted history.

Johansen with restricted trend: Y = [ln corn, ln soybeans, ln wheat], t = weekly index from 0 at the first observation. For each usable t, regress both dY_t and Z_t = [Y_{t-1}, t] on [1, dY_{t-1}, dY_{t-2}, dY_{t-3}] and keep the residuals R0 and R1. Form S00 = R0'R0/T, S11 = R1'R1/T and S01 = R0'R1/T. Solve |lambda*S11 - S01' S00^-1 S01| = 0, for example with L = cholesky(S11), then eigh(L^-1 S01' S00^-1 S01 L^-T) and beta = L^-T v. Take the two eigenvectors with the largest eigenvalues (a 4x2 matrix B) and compute B_n = B @ inv(B[:2, :]), so the top block is the identity.

Raw corn gap: u = ln corn + B_n[2,0]*ln wheat + B_n[3,0]*t. Subtract its mean over the estimation weeks. Soybeans use column 1 in the same way.

Schedule: let k be the number of weekly closes dated 2023-12-29 or later up to and including today, minus 1. Set new weights if k % 4 == 0, otherwise return 'no change'.

Hedge ratio: h = cov(r_crop, r_wheat) / var(r_wheat) over the last 20 weekly log returns. Keep its sign if negative.

Weights: s_c = sign(corn gap), s_s = sign(soybean gap). ZC = -0.5*s_c, ZS = -0.5*s_s, ZW = 0.5*(s_c*h_c + s_s*h_s). Then apply the gross cap of 2.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: ZC=F is priced only from 2015-01-02: with lookback 3000 the backtest could start only 2026-12-09, leaving 0.1 years (at least config.MIN_BACKTEST_YEARS = 3 needed)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review coint-grains-arendarski-2012 --match yes` (or `--match no --note "..."`)
