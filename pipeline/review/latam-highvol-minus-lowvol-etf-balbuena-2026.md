# Betting Against Volatility in Latin American Equity Markets (`latam-highvol-minus-lowvol-etf-balbuena-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Does the betting against beta strategy work in Latin American equity markets? Evidence from Brazil, Chile, Mexico, and Peru (Paula Ferreira Balbuena, Raphael Moses Roquete, 2026). https://doi.org/10.1590/1808-057x20262676
- Found by: openalex (`doi:10.1590/1808-057x20262676#betting-against-volatility-high-minus-low-on-latin-american-`); text used: full text (https://preprints.scielo.org/index.php/scielo/preprint/download/19149/40395), read in memory, references and proofs removed (4,381 characters)
- One of several strategies in this paper: Betting against volatility, high-minus-low, on Latin American ETFs: Contrarian version based on the paper's BAV finding: each month, go long the 2 highest-volatility ETFs among EWZ, ECH, EWW, EPU and ARGT and short the 2 lowest, ranked on 252-session realised volatility, with equal gross weights on the two legs.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a Betting Against Volatility factor (long low-volatility, short high-volatility stocks, rebalanced monthly) that needs only prices, so it can be tested on country ETFs for the same four markets. The authors define it as low minus high, so that direction is kept rather than the high-minus-low flip in the request.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, Data and Sample); our own choice: Using one country ETF per market in place of individual stocks.
- Rule 2: found in the paper (Section 3.3, BAC and BAV Portfolio Construction); our own choice: Sample standard deviation estimator.
- Rule 3: found in the paper (Section 3.3, BAC and BAV Portfolio Construction); our own choice: Sorting across four country ETFs, one per quartile.
- Rule 4: found in the paper (Section 3.3, BAC and BAV Portfolio Construction)

## Notes from extraction to coding
Month-end close = last available close of each calendar month; on the decision date the current month's value is that day's close. Use 13 month-end values to get 12 returns. If any of the four ETFs lacks 13 month-end closes, return zero weights. Break exact volatility ties by ticker order in the universe list. Return 0 explicitly for the two middle ETFs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review latam-highvol-minus-lowvol-etf-balbuena-2026 --match yes` (or `--match no --note "..."`)
