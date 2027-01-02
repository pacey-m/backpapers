# One-Day Cross-Sectional Reversal in Cryptocurrencies (`crypto-daily-reversal-kakushadze-2018`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Cryptoasset Factor Models (Zura Kakushadze, 2018). https://arxiv.org/abs/1811.07860
- Found by: arxiv (`arxiv:1811.07860`); text used: full text (https://arxiv.org/html/1811.07860), read in memory, references and proofs removed (9,691 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms no portfolio and tests no trade, but it measures a strong negative cross-sectional relation between a coin's previous-day open-to-close return and its next-day return. That pattern can be traded with its own timing using intraday crypto data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, Setup and Data); our own choice: The three coins and the fill at the start of the next day are our choices, forced by the available intraday data.
- Rule 2: found in the paper (Section 2.2.3, Momentum)
- Rule 3: found in the paper (Section 1, Introduction); our own choice: Splitting at the cross-sectional average is our choice.
- Rule 4: found in the paper (Section 3, Concluding Remarks); our own choice: Equal weights within each side, 100% gross exposure and the handling of ties and missing bars are our choices.
- Rule 5: found in the paper (Section 2.1, Setup and Data); our own choice: Having no stop, filter or scaling, and resetting the weights daily, is our plain implementation of the one-day return period.

## Notes from extraction to coding
Intraday strategy with one bar per day and a single decision time, "close" (24:00 UTC); the order fills at the next day's open. At each decision, use only the open and close of the daily bar that has just completed. Exclude a coin for that day if its open or close is missing or not positive. Take the average over the valid coins only. Always return full target weights (zero for unselected or invalid coins), not 'no change'. With three coins the usual result is one coin on one side at 50% and two on the other at 25% each. Treat signals within about 1e-12 of the average as equal to it.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-daily-reversal-kakushadze-2018 --match yes` (or `--match no --note "..."`)
