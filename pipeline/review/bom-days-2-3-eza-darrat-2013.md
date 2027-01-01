# South African Beginning-of-Month Effect: Hold Trading Days Two and Three (`bom-days-2-3-eza-darrat-2013`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Seasonal Anomalies: A Closer Look at the Johannesburg Stock Exchange (Ali F. Darrat, 2013). https://doi.org/10.7903/cmr.10629
- Found by: openalex (`doi:10.7903/cmr.10629#jse-beginning-of-month-days-2-3`); text used: full text (https://research-repository.griffith.edu.au/server/api/core/bitstreams/59ea6d15-0c34-56bf-b941-faeb8c862df9/content), read in memory, references and proofs removed (3,763 characters)
- One of several strategies in this paper: JSE beginning-of-month days 2-3: Long EZA only for the 2nd and 3rd trading days of each month (the paper's strong beginning-of-month effect), in cash otherwise, daily rebalance.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states an explicit trade for its beginning-of-the-month effect: buy at the close of the first trading day of each month and sell at the close of the third. It needs only daily closes, and EZA is a close proxy for the South African market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Data section, p. 158); our own choice: EZA as proxy and counting trading days on the NYSE calendar
- Rule 2: found in the paper (Empirical Results, p. 161); our own choice: 100% of NAV
- Rule 3: found in the paper (Empirical Results, p. 161)
- Rule 4: our own choice: Holding uninvested cash outside the window, with no short, filter or stop

## Notes from extraction to coding
Weight is 1 if the decision date is the last NYSE session of its month or the first NYSE session of its month, else 0.

First session of the month: the previous date in the price history is in a different month.

Last session of the month: this must be known without future data. Take the next weekday after the date, skipping NYSE holidays that can fall at a month end, and check whether it is in a different month. The relevant holidays are Good Friday (Easter Sunday minus 2 days, using the standard Gregorian computus) and Memorial Day (last Monday of May, which can be 31 May). New Year's Day is already in the new month, so it needs no handling. One-off closures can be ignored.

Example: 2018-03-29 is the last session of March 2018 because 2018-03-30 was Good Friday. Do not use a rebalance-on-change shortcut that would drop the position between the two decision days.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bom-days-2-3-eza-darrat-2013 --match yes` (or `--match no --note "..."`)
