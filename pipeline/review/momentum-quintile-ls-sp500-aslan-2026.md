# Annual Winner-Minus-Loser Quintile Momentum (12-Month Formation, 12-Month Holding) (`momentum-quintile-ls-sp500-aslan-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Borsa İstanbul Hisse Senedi Piyasasında Momentum ve Zıtlık Stratejilerinin Kriz Dönemlerinde İncelenmesi (Sevde ASLAN, Özge Sezgin Alp, 2026). https://doi.org/10.20491/isarder.2026.2331
- Found by: openalex (`doi:10.20491/isarder.2026.2331`); text used: full text (https://isarder.org/index.php/isarder/article/download/2718/2636), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper ranks stocks on their past 12 months of market-adjusted returns and compares the top and bottom 20% over the next 12 months, which daily prices are enough to compute. Borsa İstanbul stocks are not in our data, so S&P 500 members stand in for them.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Research Method, p. 3014); our own choice: S&P 500 point-in-time members replace the BIST 100 sample; the requirement of 13 month-end closes
- Rule 2: found in the paper (Section 4, p. 3018 (and Table 3)); our own choice: Forming at once from the latest December window at the start of the backtest
- Rule 3: found in the paper (Section 3.2, p. 3016)
- Rule 4: found in the paper (Section 3.1, p. 3015); our own choice: Rounding the group size down
- Rule 5: found in the paper (Section 2.2, p. 3013); our own choice: Each leg sized at 100% of NAV
- Rule 6: found in the paper (Section 4, p. 3018); our own choice: Buy-and-hold without re-weighting during the year

## Notes from extraction to coding
Month-end closes are the last session of each calendar month. The formation window is the 13 month-end closes from December of year Y-1 to December of year Y. Use only completed December month-ends: a call at any other month-end with no open positions uses the previous December's window, restricted to stocks that are members on the current decision date and have all 13 closes. Otherwise, return 'no change' outside December. No market series is needed, because subtracting a common market return does not alter the ranking: score each stock as the sum of its 12 monthly simple returns, not the compounded return. Break ties by ticker name. In December, stocks no longer selected get weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momentum-quintile-ls-sp500-aslan-2026 --match yes` (or `--match no --note "..."`)
