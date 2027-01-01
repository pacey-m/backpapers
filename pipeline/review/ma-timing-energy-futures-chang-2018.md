# Daily Moving Average Timing on Brent Oil Futures (MA40 to MA200) (`ma-timing-energy-futures-chang-2018`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Moving Average Market Timing in European Energy Markets: Production Versus Emissions (Chia‐Lin Chang, Jukka Ilomäki, Hannu Laurila, Michael J. McAleer, 2018). https://doi.org/10.3390/en11123281
- Found by: openalex (`doi:10.3390/en11123281`); text used: full text (https://www.mdpi.com/1996-1073/11/12/3281/pdf?version=1543131450), read in memory, references and proofs removed (8,548 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states a complete long-or-cash moving average rule and tests it on Brent oil futures, among other markets. Brent futures are available with enough history, so the rule is computed in full on that market; the other markets have no usable data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.07, annual return: None, annual vol: None
- Where: Brent Oil, daily frequency, average of MA40 to MA200, Appendix A, Table A1 (p. 19). Sample 2 December 2008 to 28 September 2018.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, p. 3); our own choice: Trading Brent alone, because the other markets lack data, and using the CME front contract.
- Rule 2: found in the paper (Section 4, p. 8)
- Rule 3: found in the paper (Section 4, p. 8)
- Rule 4: found in the paper (Section 4, p. 11, and Appendix A, Table A1); our own choice: Holding the average of the nine daily rules as one position and choosing the daily frequency among the seven.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade only Brent, where the paper finds mixed evidence, and drop carbon, its main asset, as unavailable. The US-listed ETF KEUA holds EU allowance futures. Apply the nine daily MA rules to KEUA. Keeping Brent too would require an ETF such as BNO, so both come from one market. (the paper: "beats random timing for carbon emission allowances, coal, and renewable energy")

## Notes from extraction to coding
Use the last N closes of BZ=F up to and including the decision date for each window. Hold weight 0 until 200 closes are available (history starts in 2012, so this does not affect 2018 onward). A close equal to its average counts as not long. Return target weight k/9 on every session. Use only ratios and averages of the back-adjusted series.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma-timing-energy-futures-chang-2018 --match yes` (or `--match no --note "..."`)
