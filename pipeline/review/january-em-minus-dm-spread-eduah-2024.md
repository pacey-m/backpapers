# January Effect in Selected National Stock Markets (`january-em-minus-dm-spread-eduah-2024`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Comparative analysis of stochastic seasonality, January effect and market efficiency between emerging and industrialized markets (Nancy Eduah, Godwin Debrah, Emmanuel Kojo Aidoo, Felix O. Mettle, 2024). https://doi.org/10.1016/j.heliyon.2024.e28301
- Found by: openalex (`doi:10.1016/j.heliyon.2024.e28301`); text used: full text (https://www.ncbi.nlm.nih.gov/pmc/articles/11004529), read in memory, references and proofs removed (9,757 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper finds significantly higher January returns in seven national stock markets, six of which can be traded with country ETFs and a calendar rule. It does not trade or propose an emerging-minus-developed spread, so the entry is a long-in-January rule on the markets where the effect was found.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.3, discussion of Table 4); our own choice: Country ETFs as proxies; Portugal omitted; trading only the significant markets.
- Rule 2: found in the paper (Section 4.3, Test for January effect); our own choice: Turning the regression test into a long position.
- Rule 3: found in the paper (Section 4.3, discussion of Tables 4 and 5); our own choice: Exact trade timing around the month boundary.
- Rule 4: our own choice: Equal weights of 1/6, 100% invested, no rebalancing within January.
- Rule 5: found in the paper (Section 1, Introduction); our own choice: Holding cash outside January and the exact exit timing.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules hold all 19 markets in January, but the paper finds a January effect in only seven (Section 4.3, Tables 4–5) and none in the other 13. Hold only Brazil (EWZ), Ireland (EIRL), South Africa (EZA), Turkey (TUR), Denmark (EDEN) and Italy (EWI), equally weighted; Portugal has no ETF. (the paper: "a majority (13 out of 20) had no January effect")

## Notes from extraction to coding
For decision date d in December or January, compute last = pd.offsets.BMonthEnd().rollforward(d) and entry_or_exit_day = last - pd.offsets.BDay(1). No NYSE holiday falls on these dates. Enter when d is that day in December and exit when d is that day in January. Return 'no change' on every other day. If the backtest's first call falls in January before the exit day and no position is held, enter then. If an ETF has no price on the entry date, split the weight equally among those that do.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review january-em-minus-dm-spread-eduah-2024 --match yes` (or `--match no --note "..."`)
