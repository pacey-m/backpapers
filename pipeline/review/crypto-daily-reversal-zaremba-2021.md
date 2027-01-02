# One-Day Reversal in the Cross-Section of Cryptocurrencies (`crypto-daily-reversal-zaremba-2021`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Up or down? Short-term reversal, momentum, and liquidity effects in cryptocurrency markets (Adam Zaremba, Mehmet Hüseyin Bilgin, Huaigang Long, Aleksander R. Mercik, Jan Jakub Szczygielski, 2021). https://doi.org/10.1016/j.irfa.2021.101908
- Found by: openalex (`doi:10.1016/j.irfa.2021.101908`); text used: full text (https://earsiv.medeniyet.edu.tr/server/api/core/bitstreams/3e37aa89-3fde-4d77-9ec8-605e846962e6/content), read in memory, references and proofs removed (12,739 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms and tests daily quintile long-short portfolios on the previous day's return, which daily crypto closes can compute. Our copy is loose: it covers only large surviving coins and trades one day later than the paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and variables (sample filters)); our own choice: The list of 30 Yahoo coins.
- Rule 2: found in the paper (Section 3, Data and variables, Eq. (1))
- Rule 3: found in the paper (Section 4.2, Portfolio sorts); our own choice: Rounding of the quintile size, tie-breaking and the 10-coin minimum.
- Rule 4: found in the paper (Section 4.2, Portfolio sorts); our own choice: Equal rather than value weights. The legs are long low and short high, the side that earns the reported reversal.
- Rule 5: found in the paper (Section 3, Data and variables); our own choice: Execution at the close of day d+1, which the engine imposes.

## Notes from extraction to coding
Daily decisions on every UTC calendar day; always return a full set of target weights (never 'no change'), with zero for coins not selected. Use only the closes on d and d-1 and the volume on d; do not forward-fill prices, and treat a coin with a missing value on either day as ineligible (some coins start in late 2017 or may stop updating). Sort ascending by (signal, ticker): the first k are the longs and the last k the shorts. With n = 30, k = 6 and each position is about 16.7% of NAV. Gross exposure is exactly 2.0; avoid floating-point sums above 2. No warm-up beyond one previous close is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-daily-reversal-zaremba-2021 --match yes` (or `--match no --note "..."`)
