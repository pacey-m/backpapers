# 800-Day Moving Average Timing on the Dow (`sparse-ma-timing-dia-chang-2018`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Long Run Returns Predictability and Volatility with Moving Averages (Chia‐Lin Chang, Jukka Ilomäki, Hannu Laurila, Michael J. McAleer, 2018). https://doi.org/10.3390/risks6040105
- Found by: openalex (`doi:10.3390/risks6040105`); text used: full text (https://www.mdpi.com/2227-9091/6/4/105/pdf?version=1537609933), read in memory, references and proofs removed (7,928 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a moving-average market-timing rule on the Dow Jones Industrial Average, switching to three-month T-bills, and our data covers both legs. The authors' headline result concerns the three-year (800-day) window, so that window replaces the 600-day, every-22nd-session version in the earlier entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.58, annual return: 0.081, annual vol: 0.131
- Where: MA800 daily, DJIA, 1988-2017, 0.1% cost per transaction. Sharpe ratio from the Section 4 text and Table 8 (includes dividends, risk-free rate 2.2%). Return and volatility from Table 4; the return is before dividends.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, data paragraph, p. 5); our own choice: DIA and BIL as the traded stand-ins for the index and the Treasury bill
- Rule 2: found in the paper (Section 4, p. 5); our own choice: Picking the 800-day window with daily sampling among the tested versions
- Rule 3: found in the paper (Section 4, trading rule paragraph, p. 5); our own choice: Treatment of an exact tie
- Rule 4: found in the paper (Section 4, trading rule paragraph, p. 5)
- Rule 5: found in the paper (Section 4, trading rule paragraph, p. 5)

## Notes from extraction to coding
Universe is ^DJI, DIA, BIL; ^DJI always has weight 0. Take the ^DJI closes up to and including the decision date, drop missing values, and require at least 800 of them; otherwise return all-zero weights. The average is the mean of the last 800 values, including the current one. The comparison is strict: close > average means DIA, else BIL. The engine's next-close execution matches the paper's timing, so add no extra lag. Do not shorten the window to start earlier.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sparse-ma-timing-dia-chang-2018 --match yes` (or `--match no --note "..."`)
