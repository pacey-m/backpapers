# Bitcoin Timing from Lagged Traditional-Market Returns (`crossmarket-bitcoin-noskov-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Efficiency of the Cryptocurrency Market After the COVID-19 Pandemic (Nikita A. Noskov, Шилов Кирилл Дмитриевич, 2022). https://doi.org/10.18288/1994-5124-2022-6-140-165
- Found by: openalex (`doi:10.18288/1994-5124-2022-6-140-165`); text used: full text (https://cyberleninka.ru/article/n/effektivnost-rynka-kriptovalyut-posle-pandemii-covid-19/pdf), read in memory, references and proofs removed (5,633 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors test a trading rule that buys or sells a cryptocurrency on a next-day return forecast from lagged stock, volatility and dollar indices. A crypto-pair universe cannot also hold those index signals, so it is built as a loose Bitcoin-only copy through GBTC on NYSE sessions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (English abstract); our own choice: GBTC as the traded stand-in for Bitcoin, and trading Bitcoin alone
- Rule 2: found in the paper (Section 2, market information indicators); our own choice: closing prices and forward-filling of missing factor prices
- Rule 3: found in the paper (Section 2, text below the model equation; lag counts in Table 3)
- Rule 4: found in the paper (Section 3, description of Table 4 columns); our own choice: picking the 30-day window among those the paper reports; counting days as NYSE sessions
- Rule 5: found in the paper (Conclusions, description of the trading system)
- Rule 6: NOT found in the paper
- Rule 7: NOT found in the paper

## Notes from extraction to coding
Build the factor price frame on the NYSE session index, forward-fill it, then take log differences. Build the regressors as shifted factor returns: column (factor, k) at row s is the factor's return at s-k. The training set is the 30 rows s = t-29..t. The forecast row uses returns at t, t-1, ..., t-k+1 for each factor. Use numpy.linalg.lstsq with an intercept column (21 parameters, 30 observations). At least 35 return rows (30 observations plus 5 lags) are needed before the first decision; stay in cash until then. If any value in the training set or forecast row is NaN or infinite, return no change. Only GBTC may carry a non-zero weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crossmarket-bitcoin-noskov-2022 --match yes` (or `--match no --note "..."`)
