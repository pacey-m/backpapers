# Equal-Weighted Dollar Carry Trades (`carry-trade-burnside-2012`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Understanding the profitability of currency-trading strategies (Craig Burnside, Martin S. Eichenbaum, Sérgio Rebelo, 2012). http://hdl.handle.net/10419/103224
- Found by: openalex (`title:understanding the profitability of currency trading strategies`); text used: full text (https://www.econstor.eu/bitstream/10419/103224/1/732714699.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define a monthly, equal-weighted carry trade against the US dollar (and a momentum strategy) and report what each earned. Both can be computed from our G10 spot and interest-rate data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.86, annual return: 0.045, annual vol: 0.052
- Where: Section 'Properties of Payoffs to Carry and Momentum', pp. 10-11: equal-weighted carry-trade portfolio of the 20-currency set, monthly, March 1976 to January 2012.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Properties of Payoffs to Carry and Momentum, p. 10); our own choice: Restriction to the nine available G10 currencies, with one euro for the euro-area currencies.
- Rule 2: found in the paper (Properties of Payoffs to Carry and Momentum, p. 10); our own choice: Execution at the next session's close after the month-end decision.
- Rule 3: found in the paper (Introduction, p. 10); our own choice: No position when the rate difference is zero or missing.
- Rule 4: found in the paper (Properties of Payoffs to Carry and Momentum, p. 10); our own choice: Fixed 1/9 size per currency, with unused slices left idle.

## Notes from extraction to coding
The signal is the foreign rate minus the USD rate. Assuming the engine's pair differential is base minus quote, use it as is for X_USD pairs and flip its sign for USD_X pairs; check the engine's convention. The target weight is sign(foreign minus USD) / 9, multiplied by -1 for USD_X pairs. Keep the divisor at 9, the size of the universe. No lookback is needed, so the first decision can be the first month-end with rates available. Return the full target weights at every month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-trade-burnside-2012 --match yes` (or `--match no --note "..."`)
