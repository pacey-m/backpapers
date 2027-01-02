# Top-Two Sector ETF Rotation on Six-Month Returns (`etf-sector-rotation-dilellio-2011`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: ETF trading strategies to enhance client wealth maximization (James A. DiLellio, Darrol J. Stanley, 2011). https://doi.org/10.61190/fsr.v20i2.4698
- Found by: openalex (`doi:10.61190/fsr.v20i2.4698`); text used: full text (https://openjournals.libs.uga.edu/fsr/article/download/4698/3666), read in memory, references and proofs removed (3,034 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests a fully stated sector rotation rule (nine sector SPDRs plus IWM, the top two by six-month return, reviewed monthly) and reports its net result, and every instrument has free daily data. It is the clearest signal-based rule among the 18 strategies, many of which are proprietary or static allocations.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 4, p. 152, Sector Rotation Strategy, 2004-2008 net of costs: cumulative return 9.0% and Sharpe ratio (0.000). Note 3 says the Sharpe ratio is for the five-year period and not annualised, so no annualised figure is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Appendix, section 1 (Sector rotation strategy))
- Rule 2: found in the paper (Appendix, section 1 (Sector rotation strategy))
- Rule 3: found in the paper (Appendix, section 1 (Sector rotation strategy)); our own choice: Equal 50% weights; the paper gives no weighting.
- Rule 4: found in the paper (Appendix, section 1 (Sector rotation strategy)); our own choice: Leaving an unchanged pair untraded instead of re-balancing it to equal weights.

## Notes from extraction to coding
Month-end closes are the adjusted close on the last NYSE session of each month; seven month-end observations are needed (current plus six earlier). On the first decision, buy the top two at 50% each. In later months, compare the selected set with the set currently held (order does not matter) and return 'no change' if identical. If returns tie exactly, break the tie by the order of the instruments list (our choice). If the engine cannot return 'no change' with monthly rebalancing, return 50/50 target weights for the selected pair each month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review etf-sector-rotation-dilellio-2011 --match yes` (or `--match no --note "..."`)
