# Long-Formation Contrarian: Buy Past Losers, Short Past Winners (`long-formation-contrarian-ls-hsieh-2011`)

- Outcome: **failed** on 2026-12-31 (AI-generated, unverified)
- Paper: Tests of the Overreaction Hypothesis and the Timing of Mean Reversals on the JSE Securities Exchange (JSE): the Case of South Africa (Heng-Hsing Hsieh, Kathleen Hodnett, 2011). https://www.econstor.eu/bitstream/10419/49035/1/665966563.pdf
- Found by: openalex (`title:tests of the overreaction hypothesis and the timing of mean reversals on the jse securities exchange jse the case of south africa`); text used: full text (https://www.scienpress.com/Upload/JAFB%2fVol%201_1_5.pdf), read in memory, references and proofs removed (2,302 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The strategy is a price-only long-loser, short-winner sort that can be tested on S&P 500 stocks. The authors' 60-month formation period exceeds the available stock price history, so it has to be shortened to 24 months, which makes this a loose test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Research Methodology (monthly formation of the timing strategy)); our own choice: S&P 500 members in place of the top 100 JSE shares; the requirement of a price at both ends
- Rule 2: found in the paper (Section 3, Equation 1); our own choice: 24-month formation period instead of 60
- Rule 3: found in the paper (Section 3, portfolio formation)
- Rule 4: found in the paper (Section 3, monthly reverse relative strength strategy); our own choice: each side sized at 100% of NAV
- Rule 5: found in the paper (Section 3, market timing of mean reversal)

## What a second reading of the paper found
Sent back for correction before the code was written.

- Formation is set to 24 months, but about 700 sessions allow roughly 33. The paper uses 60 and finds reversal stronger with longer formation, so the forced change should be minimal: rank on the return over the longest available window (about 33 months, ~693 sessions). (the paper: "portfolios with longer formation periods")

## Notes from extraction to coding
Month-end closes are the last available session of each calendar month in the price window. A lookback of 24 months needs 25 month-ends, about 505 sessions. If the month-end 24 months back is not yet in the data, return no positions; do not use a shorter lookback. Stock prices start in 2016, so the first portfolio may only be formed in early 2018. Drop stocks with a missing price at either end. Break ties by ticker name so the result is deterministic. If fewer than 40 stocks are eligible, hold nothing. Stocks that leave the selection get weight 0.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 510 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review long-formation-contrarian-ls-hsieh-2011 --match yes` (or `--match no --note "..."`)
