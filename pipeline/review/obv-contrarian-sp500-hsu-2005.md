# Contrarian On-Balance Volume Crossover on the S&P 500 (`obv-contrarian-sp500-hsu-2005`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Re-Examining the Profitability of Technical Analysis with White’s Reality Check (Po‐Hsuan Hsu, Chung‐Ming Kuan, 2005). https://www.econ.sinica.edu.tw/~econ/pdfPaper/04-A003.pdf
- Found by: openalex (`title:re examining the profitability of technical analysis with whites reality check#s-p-500-contrarian-on-balance-volume-crossover`); text used: full text (https://www.econ.sinica.edu.tw/~econ/pdfPaper/04-A003.pdf), read in memory, references and proofs removed (5,779 characters)
- One of several strategies in this paper: S&P 500 contrarian on-balance-volume crossover: The paper's best S&P 500 rule by mean return (not significant). Compare the 5-day and 10-day moving averages of on-balance volume and take the opposite of the trend signal (short when the 5-day is above the 10-day, long when below). Daily, traded with SPY.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states this rule (contrarian 5/10-day crossover of on-balance volume) and reports its return on the S&P 500, and it can be computed from daily prices and volume. It uses a different signal and instrument from the two entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.1538, annual vol: None
- Where: Table 2 and footnote 4: best S&P 500 rule by mean return (contrarian OBV, 10-5 day cross MA), in sample 1990-2000, annualised mean daily return, without transaction costs; Reality Check p-value 0.22 (not significant). No Sharpe ratio is reported for this rule.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, Data); our own choice: Using the volume reported for the S&P 500 index instead of total NYSE volume.
- Rule 2: found in the paper (Section 3.1, Simple Trading Rules); our own choice: The OBV formula is not written out in this paper; the standard definition is used.
- Rule 3: found in the paper (Table 2, note b); our own choice: Reading the note as a plain crossover with no band, delay or holding period, as none is mentioned.
- Rule 4: found in the paper (Section 3.2, Contrarian Trading Rules); our own choice: No position when the two averages are equal.
- Rule 5: found in the paper (Section 4.1, Data); our own choice: Filling at the next session's close is the engine's convention.

## Notes from extraction to coding
Only SPY gets a non-zero weight. OBV = cumsum(sign(close.diff()) * volume) on ^GSPC. The starting level of the running total does not affect the difference between the two averages, so any window with at least 11 closes works (10 OBV changes are enough). Treat a difference within floating-point tolerance of zero as a tie (weight 0). If the index volume is missing or zero on a session within the window, treat that session's OBV change as zero; if today's data are missing altogether, return no change.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review obv-contrarian-sp500-hsu-2005 --match yes` (or `--match no --note "..."`)
