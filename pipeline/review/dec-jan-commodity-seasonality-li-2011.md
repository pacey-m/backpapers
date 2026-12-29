# December-January Seasonality Applied to Commodity Futures (`dec-jan-commodity-seasonality-li-2011`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Monthly seasonality in currency returns: 1972-2010 (Bin Li, Benjamín Liu, Robert J. Bianchi, Jen‐Je Su, 2011). http://hdl.handle.net/10072/42725
- Found by: openalex (`title:monthly seasonality in currency returns 1972 2010#december-january-dollar-seasonality-in-commodity-futures`); text used: full text (https://research-repository.griffith.edu.au/server/api/core/bitstreams/f039add3-114b-5cfa-a668-e7753eea6792/content), read in memory, references and proofs removed (1,533 characters)
- One of several strategies in this paper: December-January dollar seasonality in commodity futures: Apply the same calendar rule to dollar-priced commodity futures (GC=F, SI=F, HG=F, PL=F, CL=F, HO=F, ZC=F, ZS=F): equal-weight long in December, short in January, flat otherwise, with daily rebalancing only at the switch dates.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests only currencies and has no commodity results, and its currency strategy is already a separate entry. This entry applies the authors' December-long, January-short rule, with unchanged timing, to another market: dollar-priced commodity futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The paper tests no commodities: the eight futures and equal 1/8 weights at 100% gross exposure are ours.
- Rule 2: found in the paper (Analysis and results, p. 10 (stated for currencies)); our own choice: Applying the rule to commodity futures instead of currencies; deciding one session early to match the month-end fill.
- Rule 3: found in the paper (Analysis and results, p. 10 (stated for currencies)); our own choice: Applying the rule to commodity futures instead of currencies; deciding one session early to match the month-end fill.
- Rule 4: found in the paper (Analysis and results, p. 9 (stated for currencies)); our own choice: Staying flat from February to November and not rebalancing within a month.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry trades eight commodity futures, but the paper has no commodity strategy, side or main. It tests December and January seasonality only in eight currencies against the US dollar, which are computable here. The rules should use those currencies (long foreign currency in December, short in January), or the entry should be dropped.

## Notes from extraction to coding
Rebalance daily. Orders fill at the next session's close, so each switch is decided on the second-to-last NYSE session of November, December and January. Determine this from the calendar, not from future data: count the NYSE sessions remaining in the month after the decision date (weekdays minus holidays), and switch when exactly one remains.

Holidays that matter:
- November: Thanksgiving, the fourth Thursday. The Friday after it is a session.
- December: Christmas on 25 December, observed on Friday the 24th if the 25th is a Saturday, or Monday the 26th if it is a Sunday. 31 December is a session whenever it is a weekday, even if 1 January is a Saturday.
- January: no holiday falls in the last days of the month.

First decision, or any time the strategy holds nothing outside a switch date: a trade decided today fills at the next session's close and first earns the return to the close of the session after that. If that second session is in December, go long; if it is in January, go short; otherwise stay flat. This lets a backtest starting in early January 2018 open the short position at once.

On all other days return 'no change'. If a market has no price on a switch date, give it weight 0 and leave the others at 1/8.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dec-jan-commodity-seasonality-li-2011 --match yes` (or `--match no --note "..."`)
