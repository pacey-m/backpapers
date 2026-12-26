# Low-Correlation Stocks with a 45/55 Stock-Bond Mix (`lowcorr-allocation-shaukat-2019`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Impact of Portfolio Strategies on Portfolio Performance and Risk (Zunera Shaukat, Shahzad Ahmad, 2019). https://doi.org/10.5430/ijba.v10n1p73
- Found by: openalex (`doi:10.5430/ijba.v10n1p73`); text used: open-access PDF (http://sciedupress.com/journal/index.php/ijba/article/download/14833/9113), read in memory, references and proofs removed (6,435 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper compares portfolio allocation schemes, and its strategic allocation (stocks chosen for low correlation with each other, 45% stocks and 55% bonds) can be built from daily prices with documented assumptions. Its P/E-based and price-to-book-based variants need accounting data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.04, annual return: None, annual vol: 0.36
- Where: Table 2 (annualised portfolio measurements), row 10, Strategic Asset Allocation (45% stocks / 55% bonds), Pakistani data 2005-2017. The table's figures look internally doubtful, for example the high volatility for a bond-heavy mix.

## Notes from extraction to coding
Treat every column other than IEF as a stock candidate (the SP500 universe supplies the day's members). Take the last 253 rows and drop any stock with a missing value in them, then compute returns. Exclude zero-variance series before np.corrcoef. Average correlation = (row sum - 1) / (n - 1). Sort by (average correlation, ticker). If fewer than 253 rows of history exist, hold nothing. Do not forward-fill missing prices.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lowcorr-allocation-shaukat-2019 --match yes` (or `--match no --note "..."`)
