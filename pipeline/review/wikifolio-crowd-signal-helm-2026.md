# Nearness to the 52-Week High: Near-High minus Deep-Below-High Stocks (`wikifolio-crowd-signal-helm-2026`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: How Wise Is the Crowd? Timing and Selection Skill of Retail Social-Trading Portfolios (Christopher Helm, 2026). https://doi.org/10.6084/m9.figshare.34781523
- Found by: openalex (`doi:10.6084/m9.figshare.34781523#nearness-to-the-52-week-high`); text used: full text (https://figshare.com/articles/preprint/How_Wise_Is_the_Crowd_Timing_and_Selection_Skill_of_Retail_Social-Trading_Portfolios/34781523/1/files/70636383.pdf), read in memory, references and proofs removed (2,878 characters)
- One of several strategies in this paper: Nearness to the 52-week high: Among S&P 500 members, rank by close divided by the highest close of the last 250 sessions; go long stocks near the high (within about 3%, or the top group) and short those far below it, holding about 60 trading days. The paper presents this price-only characteristic as its strongest factor (hypothesis H1).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines the price-only signal (distance to the 52-week high), fixed buckets and a 60-day horizon in its panel baseline, all computable from S&P 500 daily closes. It does not build a portfolio from these buckets, so the long-short construction is our choice.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, Panel baseline); our own choice: S&P 500 members and weekly formation in place of the paper's 150 stocks and every fifth day
- Rule 2: found in the paper (Appendix D.2, item 5 (Features))
- Rule 3: found in the paper (Appendix D.2, item 8 (Panel baseline)); our own choice: trading the top bucket long and the bottom bucket short
- Rule 4: found in the paper (Section 5.3, Figure 3 caption); our own choice: 12 overlapping weekly cohorts
- Rule 5: our own choice: equal weighting, 100% per side, and cash when a side is empty
- Rule 6: found in the paper (Appendix D.2, item 3 (Dates)); our own choice: netting weights across cohorts

## Notes from extraction to coding
Formation dates are the current decision date plus the last session of each of the 11 preceding calendar weeks, taken from the price index. For each, use only closes up to the session before that date; the window is the last 250 rows ending there, with at least 120 non-NaN values. Rank only the columns supplied on the current date (current members). Exclude stocks with no current price. Comparisons are strict (> -0.03 and < -0.40). Always divide by 12, including when some cohorts are empty or lack history. The short group can be very small in calm markets; do not add a cap. Gross exposure is at most 2 by construction.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review wikifolio-crowd-signal-helm-2026 --match yes` (or `--match no --note "..."`)
