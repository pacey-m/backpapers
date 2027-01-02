# Crypto Cross-Sectional Momentum: Long Top Three, Short Bottom Three on EMA Signals (`crypto-xs-ema-momentum-gbadebo-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Momentum Trading in Cryptocurrencies: A Comparative Study of Time-Series and Cross-Sectional Strategies (Adedeji Daniel Gbadebo, 2026). https://doi.org/10.15388/batp.2026.1
- Found by: openalex (`doi:10.15388/batp.2026.1#crypto-cross-sectional-ema-momentum`); text used: full text (https://www.zurnalai.vu.lt/BATP/article/download/44540/42590), read in memory, references and proofs removed (3,473 characters)
- One of several strategies in this paper: Crypto cross-sectional EMA momentum: Each day rank the same eight coins on the standardised composite EMA momentum signal, go long the three highest and short the three lowest at 1/6 of capital each (Section 3.2).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a daily long-three, short-three portfolio on eight coins that needs only daily closes. It is a market-neutral relative-strength book, so its returns should differ from the time-series entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.1459, annual vol: None
- Where: Table 3, Cross-Sectional Momentum column (gross of costs, 2020-2025 sample): annual return 14.59%. The table's Sharpe ratio (0.012757) and volatility (0.029104) are daily figures, not annualised, so they are left empty here.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, Data); our own choice: How gaps longer than the forward-fill limit are handled in the series.
- Rule 2: found in the paper (Section 2.2.2); our own choice: The starting value of each EMA.
- Rule 3: found in the paper (Section 4, warm-up period); our own choice: Sample standard deviation.
- Rule 4: found in the paper (Section 4, warm-up period); our own choice: Smoothing lengths of 24 and 48 for the two shorter pairs, and 96 as the long length of the third.
- Rule 5: found in the paper (Section 2.3.1, Signal generation); our own choice: alpha = 1.
- Rule 6: found in the paper (Section 2.3.1, equation 12); our own choice: Sample standard deviation.
- Rule 7: found in the paper (Section 4, Back-test)
- Rule 8: found in the paper (Section 3.2, Cross sectional momentum portfolio); our own choice: Tie-breaking.
- Rule 9: found in the paper (Section 4, Back-test)

## Notes from extraction to coding
Use all history available up to the decision date on every call (expanding window). Each EMA is pandas ewm(alpha=1-exp(-1/L), adjust=False).mean(), computed per coin on its own non-missing closes after the limited forward fill. If the 30-day std of x_k is zero or not yet available, y_k is NaN; start the z_k smoothing at the first valid y_k. The std of u can be zero or tiny when tanh saturates: floor it at 1e-12, so S keeps the sign of u and is very large, and the tie-break on u then applies. A coin is valid when it has at least 223 closes and a finite S. If any of the eight is not valid on the decision date (including a missing current close after the forward fill), hold all cash. Return the full weight vector every day rather than 'no change'.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-xs-ema-momentum-gbadebo-2026 --match yes` (or `--match no --note "..."`)
