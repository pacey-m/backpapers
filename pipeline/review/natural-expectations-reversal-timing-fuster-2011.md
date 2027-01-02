# Long-Horizon Market Reversal: Fade Strong Years Two to Five Years Later (`natural-expectations-reversal-timing-fuster-2011`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Natural Expectations, Macroeconomic Dynamics, and Asset Pricing (Andreas Fuster, Benjamin M. Hebert, David Laibson, 2012). https://doi.org/10.1086/663989
- Found by: openalex (`doi:10.1086/663989`); text used: full text (https://www.nber.org/papers/w17301.pdf), read in memory, references and proofs removed (17,523 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is a model with no tested portfolio, but it measures on US data that a year's stock excess return is negatively related to the excess returns two to five years later. That pattern can be traded on S&P 500 futures, with a trading rule that is ours.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.2, footnote 35); our own choice: S&P 500 futures as the traded instrument; monthly evaluation with changes only at the turn of the year
- Rule 2: found in the paper (Section 4.2, moment 1); our own choice: Measuring the annual excess return from ES=F year-end settlements
- Rule 3: found in the paper (Section 4.2, moment 6); our own choice: Going short above this mean and long below it
- Rule 4: found in the paper (Section 4.2)
- Rule 5: our own choice: Four equally weighted overlapping annual slices
- Rule 6: our own choice: Stay in cash until all four signal years are available

## Notes from extraction to coding
Use all ES=F history available (data from 2012), with no shorter window. Year-end price = last available settlement dated in that calendar year. A year's return exists only if a price exists in both that year and the year before; never treat a partial first year as a full one. At a month-end decision on date d, set Y = d.year + 1 if d.month == 12, else d.year. The years needed are Y-5 to Y-2, so the current year's return is never used. The first target in 2018 needs year-end prices for 2012 through 2016. If any of the four returns is missing, return zero weight. Compare with 0.0744 as a simple (not log) annual return. Return the target weight on every month-end call.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review natural-expectations-reversal-timing-fuster-2011 --match yes` (or `--match no --note "..."`)
