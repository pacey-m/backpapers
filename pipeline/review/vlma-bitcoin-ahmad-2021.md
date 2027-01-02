# Bitcoin 5/15-Day Moving Average Crossover in 15-Day Trading Periods (`vlma-bitcoin-ahmad-2021`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Using algorithmic trading to analyze short term profitability of Bitcoin (Iftikhar Ahmad, Muhammad Ovais Ahmad, Mohammed A. Alqarni, Abdulwahab Ali Almazroi, Muhammad Imran Khan Khalil, 2021). https://doi.org/10.7717/peerj-cs.337
- Found by: openalex (`doi:10.7717/peerj-cs.337`); text used: full text (https://pmc.ncbi.nlm.nih.gov/articles/PMC7959592/), read in memory, references and proofs removed (7,116 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests moving-average trading rules on daily Bitcoin prices over short trading periods, and their signal can be computed from BTC-USD. The copy is loose because the paper's headline reservation-price rule is not defined well enough to rebuild, and its exchange-rate convention and band formula leave important choices open.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Research Questions and Data Set, Data); our own choice: Yahoo BTC-USD as the source, the UTC close as the decision time, full investment and no short position.
- Rule 2: found in the paper (Experimental Setup and Methodology, parameter paragraph); our own choice: Simple averages including the current day, computed across period boundaries, on the dollar price of Bitcoin.
- Rule 3: found in the paper (Introduction); our own choice: Consecutive non-overlapping periods of calendar days anchored at 1 January 2011, each starting in cash.
- Rule 4: found in the paper (Moving average based rules); our own choice: The multiplicative form of the 1% band and the comparison with the previous day to detect the crossing.
- Rule 5: found in the paper (Moving average based rules); our own choice: The multiplicative form of the band, and a sell moving to cash with no short position.
- Rule 6: found in the paper (Evaluation criterion); our own choice: Forced exit on the last day of the period, and allowing repeated round trips within a period.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules use VLMA(5,15,0.01), picked only because it is listed first. RP* cannot be computed from this text, but among moving-average rules the paper's best is VLMA(10,30,0.02): highest on Bitcoin (GPR 1.041) and best on average across assets (Table 3). Use 10/30-day averages with a 2% band. (the paper: "On average, VLMA(10, 30, 0.2) is the best performing algorithm over all asset")
- Rules run continuously, carrying positions indefinitely. The paper trades within separate trading periods (30 days for the 10/30 rules, 15 for 5/15) and counts only buy-sell pairs completed inside a period. Nothing forces this change. Start each period in cash, trade the signals, and close any open position at period end. (the paper: "returns are only calculated for trading periods when at least one buy transaction")

## Notes from extraction to coding
Period index = floor((decision date - 2011-01-01).days / 15), using calendar days; the offset within the period is the remainder (0 to 14). Rebuild the position on every call, with no stored state: start at 0 on offset 0 of the current period and walk forward through the days up to the decision date, applying the buy and sell crossings. A crossing on offset 0 counts, comparing with the previous day (the last day of the prior period). If the decision date is at offset 14, return 0. Comparisons for today's condition are strict (> and <). A crossing needs both averages on today and on the previous day, so at least 16 closes are required; otherwise the weight is 0. Always return the explicit weight (1.0 or 0).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vlma-bitcoin-ahmad-2021 --match yes` (or `--match no --note "..."`)
