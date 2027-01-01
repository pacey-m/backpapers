# Monday Rule Carried Over to Energy and Metals Futures (Our Extension) (`monday-commodity-futures-liu-2010`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Day-of-the-week effects: another evidence from top 50 Australian stocks (Benjamín Liu, Bin Li, 2010). http://hdl.handle.net/10072/35064
- Found by: openalex (`title:day of the week effects another evidence from top 50 australian stocks#monday-effect-in-energy-and-metals-futures`); text used: full text (https://research-repository.griffith.edu.au/bitstreams/377a727c-81fa-5891-b229-207348868e5a/download), read in memory, references and proofs removed (5,049 characters)
- One of several strategies in this paper: Monday effect in energy and metals futures: Apply the same Monday-only long position to the commodities behind the paper's resource stocks: CL=F, BZ=F, HG=F, GC=F and SI=F futures, equal weighted, bought at the close before the weekend and sold at Monday's close. Daily decisions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's long-Monday pattern can be applied with an unchanged weekday window to another market using futures settlement prices. The paper tests only Australian company stocks, so the commodity application is our own untested extension and is labelled as such.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The whole rule: the futures markets, their selection and the equal 20% weights. The paper tests only Australian company stocks.
- Rule 2: found in the paper (Section 4, Empirical Approaches, p. 83); our own choice: Turning the weekday return into a long position on futures; the decision timing needed by the engine
- Rule 3: found in the paper (Abstract); our own choice: Staying flat, with no short position, on the other days; the paper reports this for six stocks, not for commodities
- Rule 4: found in the paper (Section 4, Empirical Approaches, p. 83); our own choice: Skipping holiday Mondays and using no filters or scaling

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry presents a Monday-long basket of WTI, Brent, copper, gold and silver futures as the paper's side strategy. The paper tests only 49 Australian company stocks; it has no commodity or futures test. Finding Monday effects in materials and energy shares does not establish one in commodities. Drop the entry or don't attribute it to this paper.

## Notes from extraction to coding
The engine fills a decision made on t at the close of t+1, so the weight decided on t earns the return from close t+1 to close t+2. Test whether session t+2 is a Monday; do not test the weekday of t alone.

Build the NYSE calendar deterministically from dates, not from future price rows. Holidays are:
- New Year's Day (a Sunday holiday moves to Monday; a Saturday one is not observed)
- Martin Luther King Day (3rd Monday of January)
- Presidents' Day (3rd Monday of February)
- Good Friday
- Memorial Day (last Monday of May)
- Juneteenth (from 2022, weekend observance shifted to the nearest weekday)
- Independence Day (nearest weekday)
- Labor Day (1st Monday of September)
- Thanksgiving (4th Thursday of November)
- Christmas (nearest weekday)

Also treat 2018-12-05 and 2025-01-09 as closed.

Examples: a normal Thursday gives long and Friday gives flat. In Good Friday week, Wednesday gives long (filled Thursday, held to Monday). Return an explicit target (long or all zero) on every date. If an instrument has no price on t, give it weight 0 and do not redistribute its share.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review monday-commodity-futures-liu-2010 --match yes` (or `--match no --note "..."`)
