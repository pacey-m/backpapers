# Short the Weak Weekdays in Bitcoin and Stacks (`weekday-short-btc-stx-ergun-2024`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Calendar Anomalies in NFT Coins (Zeliha Can Ergün, 2024). https://doi.org/10.30784/epfad.1393529
- Found by: openalex (`doi:10.30784/epfad.1393529#day-of-the-week-effect-short-weak-days`); text used: full text (https://dergipark.org.tr/en/download/article-file/3549002), read in memory, references and proofs removed (9,524 characters)
- One of several strategies in this paper: Day-of-the-week effect, short weak days: Short Bitcoin for the returns of Thursdays and Fridays and short Stacks for the returns of Wednesdays, the days on which the paper finds lower returns, in cash otherwise. Run daily on BTC-USD and STX4847-USD.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper reports significantly lower daily returns for Bitcoin on Thursdays and Fridays and for Stacks on Wednesdays, but tests no trade, so the plainest short rule on those days is built from the pattern. It differs from the two entries already in the library in direction, signal and holding period.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and Methodology, p. 49); our own choice: The exact Yahoo ticker for Stacks (STX4847-USD).
- Rule 2: found in the paper (Section 4, Table 8 discussion, p. 54); our own choice: Trading the finding as a short position; the paper trades nothing.
- Rule 3: found in the paper (Section 4, Table 8 discussion, p. 54); our own choice: Trading the finding as a short position; the paper trades nothing.
- Rule 4: found in the paper (Section 3, Equation (1), p. 49); our own choice: The decision dates and fill timing are ours, chosen so that each position spans the measured day's close-to-close return.
- Rule 5: found in the paper (Section 4, Table 8 discussion, p. 54); our own choice: The 50% slice per coin, cash otherwise, and the absence of any filter or scaling are our choices.

## Notes from extraction to coding
Use the weekday of the decision date d (Monday = 0). STX4847-USD target is -0.5 if weekday == 0, else 0. BTC-USD target is -0.5 if weekday is 1 or 2, else 0. Return the full target for both coins on every call, zeros included, never 'no change', so that shorts are closed on time. The Wednesday decision keeps the Bitcoin short open through Friday's close. If a coin has no price on the decision date, set its weight to 0. No price history is needed beyond the current close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekday-short-btc-stx-ergun-2024 --match yes` (or `--match no --note "..."`)
