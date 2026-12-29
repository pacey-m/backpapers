# Pre-Holiday Effect in Commodity, Bond and Currency Futures (`preholiday-futures-lobao-2019`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Seasonal anomalies in the market for American depository receipts (Júlio Lob�ão, 2019). https://doi.org/10.1108/jefas-09-2018-0088
- Found by: openalex (`doi:10.1108/jefas-09-2018-0088#pre-holiday-effect-in-commodity-bond-and-currency-futures`); text used: full text (https://revistas.esan.edu.pe/index.php/jefas/article/download/72/55), read in memory, references and proofs removed (9,673 characters)
- One of several strategies in this paper: Pre-Holiday Effect in Commodity, Bond and Currency Futures: Apply the same eight-holiday, one-session long rule to non-equity futures (CL=F, GC=F, HG=F, ZN=F, ZC=F, 6E=F, 6A=F) in equal weights, in cash otherwise; daily decisions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's pre-holiday rule (the session before each of eight named US holidays) needs only daily prices and a calendar, and is applied here unchanged to another market, as this entry's assignment allows. The paper itself tests only ADR and US stock indices, so the commodity, Treasury and currency futures application is our extension.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: Applying the rule to futures, the seven markets and equal 1/7 notional weights
- Rule 2: found in the paper (Section 4.1, pre-holiday effect (Table IX discussion)); our own choice: The exact date formulas for each holiday, which follow the standard US calendar
- Rule 3: found in the paper (Table IX notes); our own choice: Weekend observance conventions and the treatment of 31 December
- Rule 4: found in the paper (Section 3, data description); our own choice: Decision two sessions ahead, to fit next-close execution
- Rule 5: found in the paper (Section 4.1, pre-holiday effect); our own choice: Holding cash on all other days, with no filters

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry trades a pre-holiday rule on commodity, Treasury and currency futures (CL, GC, HG, ZN, ZC, 6E, 6A). The paper contains no such strategy: it tests only four ADR indices and two equity indices. The entry should be dropped, or replaced by the paper's pre-holiday rule on ADR or equity instruments.

## Notes from extraction to coding
Build the calendar from date rules, since future sessions are not in the price history. An NYSE session is any weekday that is not an observed NYSE holiday. To count sessions correctly, the closure list must include the eight holidays plus Martin Luther King Day (third Monday of January) and, from 2022, Juneteenth (19 June; Saturday observed on Friday, Sunday on Monday). These two extra closures never trigger a signal. New Year's Day on a Saturday closes no weekday, but its pre-holiday session is still 31 December. Compute Easter with the standard Gregorian (anonymous or Meeus) algorithm. Generate holidays for the decision year and the following year so that late-December dates work. Take the first two sessions strictly after d from the rule-based calendar and test whether the second one is a pre-holiday session. If a future has no price on the decision date, give it zero weight and leave the others at 1/7.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review preholiday-futures-lobao-2019 --match yes` (or `--match no --note "..."`)
