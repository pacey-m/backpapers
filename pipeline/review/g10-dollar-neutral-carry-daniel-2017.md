# Dollar-Neutral G10 Carry Trade (Above vs Below Median Rate) (`g10-dollar-neutral-carry-daniel-2017`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: The Carry Trade: Risks and Drawdowns (Kent Daniel, Robert J. Hodrick, Zhongjin Lu, 2017). https://doi.org/10.1561/104.00000051
- Found by: openalex (`doi:10.1561/104.00000051#dollar-neutral-g10-carry`); text used: full text (https://doi.org/10.3386/w20433), read in memory, references and proofs removed (7,371 characters)
- One of several strategies in this paper: Dollar-neutral G10 carry: At each month-end, sort the G10 currencies by interest rate, go long the top three and short the bottom three versus USD in equal weights (dollar-neutral), using the G10 USD pairs.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines its own dollar-neutral G10 carry trade (EQ0), which needs only currency prices and interest-rate differences. It differs from the top-three, bottom-three description: it goes long the four currencies above the median rate and short the four below, at 1/9 each.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.49, annual return: 0.0161, annual vol: 0.0328
- Where: Table 8, Panel A, column EQ0 (dollar-neutral equal-weighted carry), monthly returns 1976:02-2013:08, before transaction costs (NBER Working Paper 20433).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data for the Carry Trades)
- Rule 2: found in the paper (Section 8, footnote 18)
- Rule 3: found in the paper (Section 6, Dollar Neutral and Pure Dollar Carry Trades)
- Rule 4: found in the paper (Section 6, Dollar Neutral and Pure Dollar Carry Trades)
- Rule 5: found in the paper (Section 6, Dollar Neutral and Pure Dollar Carry Trades)

## Notes from extraction to coding
Express every currency's rate as foreign minus USD. For EUR_USD, GBP_USD, AUD_USD and NZD_USD, use the pair's rate difference as given (base minus quote), and long the currency means a positive weight. For USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK, negate the pair's rate difference, and long the foreign currency means a negative weight on the pair. Compare with the median using a tiny tolerance (e.g. 1e-12) so that ties get zero weight. If a rate is missing, compute the median over the available currencies and keep each position at 1/N, where N is the number of available currencies. Trade from the first month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review g10-dollar-neutral-carry-daniel-2017 --match yes` (or `--match no --note "..."`)
