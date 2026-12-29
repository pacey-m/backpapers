# Avoid the Winners: Country ETFs Against Last Year's Leaders (`country-etf-losers-veksler-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Avoid the Winners? Momentum and Reversal Among Single-Market Equity ETFs (Vitaly Veksler, Saiteja Puppala, Eugene Pinsky, 2026). https://doi.org/10.3390/ijfs14120345
- Found by: openalex (`doi:10.3390/ijfs14120345`); text used: full text (https://www.mdpi.com/2227-7072/14/12/345/pdf), read in memory, references and proofs removed (20,850 characters), cut to the first 200,000 of 200,607 characters
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The whole study uses daily adjusted closes of 15 US-listed country ETFs, all available on Yahoo. The main result is that past winners lag the equal-weighted basket, so the entry trades the paper's Winners-versus-basket spread with its sign reversed, a hedged form of avoiding the winners.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: No figure is given for the traded direction. Table 30, Panel C (p. 40) reports an information ratio of -0.22 and a mean of -1.3% a year for the opposite spread (annual Winners minus equal-weighted basket, before costs, 2013-2025). Table 10 gives long-only Sharpe ratios of 0.33 for annual Winners and 0.41 for the basket.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, p. 12)
- Rule 2: found in the paper (Section 3.2, p. 14); our own choice: Using the annual frequency out of the five tested
- Rule 3: found in the paper (Section 3.2, p. 14)
- Rule 4: found in the paper (Section 3.2, p. 14)
- Rule 5: found in the paper (Table 30 note, Panel C, p. 40); our own choice: Trading the basket minus Winners as a single long-short position, without the volatility scaling of that panel's managed version
- Rule 6: found in the paper (Section 3.2, p. 14); our own choice: Taking the most recent year-end ranking when the backtest starts

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules short the Winners against the fifteen-fund basket (+1/15 others, -2/15 Winners). The paper's strategies are long-only, and its 'avoid the Winners' implementation is Ex-Winners (Sections 3.3, 5.1). Nothing forces long-short. Rule should be: hold ranks 6-15 long, 10% each, no shorts. (the paper: "as the most direct implementation of the rule “avoid the Winners”")
- The rules always measure formation return from the previous year-end. For the first annual ranking (2012 year-end), the paper measures all fifteen funds from 3 February 2012, INDA's first day (Section 3.2, Table 4). INDA has no 2011 year-end close. Rule should use that common start date for the 2012 ranking. (the paper: "all fifteen formation returns are measured from 3 February 2012")

## Notes from extraction to coding
The engine calls at month-ends; recompute weights only when the decision date is in December, otherwise return 'no change'. On the first call with no position (any month), use the last session of each of the two most recent completed calendar years in the price history. Take each year-end price as the last available adjusted close in that calendar year. Break exact ties in return by ticker in alphabetical order. The paper's special 3 February 2012 start date applies only to its ranking on 2012 returns, which lies before our data, so no special case is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review country-etf-losers-veksler-2026 --match yes` (or `--match no --note "..."`)
