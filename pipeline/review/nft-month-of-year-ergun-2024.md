# Month-of-the-Year Effect in NFT Coins and Bitcoin (`nft-month-of-year-ergun-2024`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Calendar Anomalies in NFT Coins (Zeliha Can Ergün, 2024). https://doi.org/10.30784/epfad.1393529
- Found by: openalex (`doi:10.30784/epfad.1393529`); text used: full text (https://dergipark.org.tr/en/download/article-file/3549002), read in memory, references and proofs removed (9,524 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms no portfolio and tests no trade, but it reports month-of-the-year, turn-of-the-month and day-of-the-week patterns in the returns of four coins, all with free daily data. The month-of-the-year effect is built here as a trade on the pattern, because it is the only one found in all four coins.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and Methodology); our own choice: 25% fixed slice per coin, cash for inactive slices, long-only with no filters
- Rule 2: found in the paper (Section 4, discussion of Table 9); our own choice: Taking a long position in these months
- Rule 3: found in the paper (Section 4, discussion of Table 9); our own choice: Taking a long position in these months
- Rule 4: found in the paper (Section 4, discussion of Table 9); our own choice: Taking a long position in January, April and May
- Rule 5: found in the paper (Section 3, Equation (4)); our own choice: Entry and exit timing that captures each month's daily returns under next-close execution
- Rule 6: our own choice: Trading only when holdings change and letting weights drift in between

## Notes from extraction to coding
STX4847-USD is Stacks on Yahoo; do not substitute STX-USD, which is a different token. Work out the month from the decision date plus 2 calendar days, not from the price index, so no future data are needed. Compare the desired set of held coins with the current positions: if they differ, return 0.25 for every desired coin and 0 for the rest, otherwise return 'no change'. This also covers a first decision that falls inside a held month. A coin with no price on the decision date gets weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review nft-month-of-year-ergun-2024 --match yes` (or `--match no --note "..."`)
