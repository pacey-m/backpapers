# Day-of-the-Week Timing on Commodity and Treasury Futures (`dow-futures-darrat-2013`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Seasonal Anomalies: A Closer Look at the Johannesburg Stock Exchange (Ali F. Darrat, 2013). https://doi.org/10.7903/cmr.10629
- Found by: openalex (`doi:10.7903/cmr.10629#day-of-the-week-timing-on-non-equity-futures`); text used: full text (https://research-repository.griffith.edu.au/server/api/core/bitstreams/59ea6d15-0c34-56bf-b941-faeb8c862df9/content), read in memory, references and proofs removed (3,763 characters)
- One of several strategies in this paper: Day-of-the-week timing on non-equity futures: Apply the same rule (long only over Wednesday, Thursday and Friday returns, flat over Monday and Tuesday) to an equal-weighted basket of GC=F, CL=F, HG=F, ZC=F and ZN=F futures, rebalanced daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper finds weak Monday and Tuesday returns and proposes treating those two days as the days to buy. This can be tested with daily futures settlements by applying the same weekday rule to non-equity markets.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The five futures markets and the equal 20% weights
- Rule 2: found in the paper (Empirical Results, p. 161); our own choice: Applying the rule to non-equity futures
- Rule 3: found in the paper (Abstract); our own choice: Entry at Tuesday's close and exit at Friday's close, and the handling of holidays
- Rule 4: our own choice: Daily rebalancing back to equal weights while long, and earning nothing on uninvested capital

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules set 20% weights only at entry and let them drift until exit, calling this their own choice. The side strategy this entry covers specifies an equal-weighted basket rebalanced daily. While long, reset each future to 20% of NAV every session; remove the matching deviation.

## Notes from extraction to coding
Find the second NYSE session after the decision date t without using future price data. Step forward over calendar days, skipping weekends and regular NYSE holidays computed by rule with pandas or plain date arithmetic.

The holidays are: New Year's Day (a Sunday holiday moves to Monday; a Saturday one is not observed), Martin Luther King Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas. Juneteenth, Independence Day and Christmas move to Friday if on Saturday and to Monday if on Sunday. Unscheduled closures can be ignored.

The target state is long if that session's weekday() is 2, 3 or 4, else flat. When long, return the 20% weights on every call (not 'no change'), so drifted positions are reset daily. When flat, return zero weights if a position is held and 'no change' otherwise. In a normal week the decision to enter is made on Monday (filled at Tuesday's close) and the decision to exit on Thursday (filled at Friday's close). If a market has no price on t, give it zero weight and do not redistribute.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dow-futures-darrat-2013 --match yes` (or `--match no --note "..."`)
