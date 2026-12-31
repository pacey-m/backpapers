# European Equities over US Market Holidays (`nyse-holiday-europe-long-casado-2011`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: The effect of US holidays on the European markets: when the cat’s away… (Jorge Casado, Luis Muga, Rafael Santamaría Aquilué, 2013). https://doi.org/10.1111/j.1467-629x.2011.00460.x
- Found by: openalex (`doi:10.1111/j.1467-629x.2011.00460.x`); text used: full text (https://academica-e.unavarra.es/bitstreams/c1c21323-19e9-44c1-a3e8-00b9745014d1/download), read in memory, references and proofs removed (5,396 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal is a holiday calendar plus the sign of the previous US session, both computable from our data. The European index futures can only be approximated with US-listed country ETFs held across the holiday, so this is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, The database); our own choice: Observed date when 4 July falls on a weekend
- Rule 2: found in the paper (Section 4, futures strategies); our own choice: SPY price one minute before the close as the measure of the US closing return
- Rule 3: found in the paper (Table 8 caption); our own choice: US close used for ETF entry
- Rule 4: found in the paper (Section 4, futures strategies); our own choice: Exit at 09:31 US Eastern on the next NYSE session
- Rule 5: found in the paper (Section 2, The database); our own choice: ETF proxies and equal 20% weights
- Rule 6: found in the paper (Table 3 caption); our own choice: Unused UK slice stays in cash
- Rule 7: found in the paper (Section 4, futures strategies); our own choice: Uninvested capital held as cash

## Notes from extraction to coding
Use 1-minute bars with two decision times, "09:31" and "close-1".

At 09:31, return all zeros if any position is held, otherwise no change. Any position held then was opened on an earlier session.

At close-1, find the next weekday (Mon-Fri) after the current date, using the date only and no future data. If it is one of the six holidays, evaluate the signal. Return the target weights if it is positive; otherwise return no change or zeros.

The SPY return is the latest available SPY price at the decision time divided by the last price of the previous session, minus 1.

Half-day sessions (for example 3 July, or the Friday after Thanksgiving) follow the same logic, with close-1 relative to the early close.

When 4 July is a Saturday, the closure is Friday 3 July and the entry is on Thursday 2 July. When it is a Sunday, the closure is Monday 5 July and the entry is on Friday 2 July.

If an ETF has no price at the decision time, give it zero weight and do not redistribute it.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review nyse-holiday-europe-long-casado-2011 --match yes` (or `--match no --note "..."`)
