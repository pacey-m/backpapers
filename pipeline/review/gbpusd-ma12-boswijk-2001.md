# Pound-Dollar 1/2-Day Moving-Average Rule (Dollars or Flat) (`gbpusd-ma12-boswijk-2001`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Success and failure of technical trading strategies in the cocoa futures market (H. Peter Boswijk, Gerwin A. W. Griffioen, Cars H. Hommes, 2001). http://papers.tinbergen.nl/01016.pdf
- Found by: openalex (`title:success and failure of technical trading strategies in the cocoa futures market#moving-average-rule-1-2-on-pound-dollar`); text used: full text (https://pure.uva.nl/ws/files/1241714/95978_259fulltext.pdf), read in memory
- One of several strategies in this paper: Moving-average rule (1, 2) on Pound-Dollar: The authors also apply their rules to the Pound-Dollar exchange rate: the same basic 1-day against 2-day moving-average rule, long or short GBP_USD with daily decisions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper applies its technical rules to the Pound-Dollar rate, and the 1/2-day moving-average rule can be computed from daily GBP_USD. The request said long or short, but the paper's exchange-rate payoff holds either the foreign or the domestic currency, so this copy is long dollars or flat, never long pounds against dollars.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.2, Pound-Dollar Exchange Rate); our own choice: Reading the series as pounds per dollar with the dollar as the foreign currency is inferred from the text, figures and interest-rate proxies.
- Rule 2: found in the paper (Section 3, Moving Average Trading Rules); our own choice: Choosing the 1-day against 2-day pair from the paper's set of rules.
- Rule 3: found in the paper (Section 4.2, Pound-Dollar Exchange Rate (payoff of a rule on the exchange rate)); our own choice: Position size of 100% of NAV stands for the paper's reinvestment of the full account.
- Rule 4: found in the paper (Section 4.2, Pound-Dollar Exchange Rate)
- Rule 5: found in the paper (Section 3, Moving Average Trading Rules, signal equation); our own choice: Holding nothing before the first signal.

## Notes from extraction to coding
Only the last two closes of GBP_USD are needed: the sign of close[t] - close[t-1] decides. A fall gives target -1.0, a rise gives target 0.0, and an exact tie (use a very small relative tolerance, about 1e-12) returns 'no change'. If the current position already matches the target, return 'no change' so that no small rebalancing trades are made. Do not invert the weights: a falling GBP_USD (stronger dollar) leads to a short GBP_USD position, and the strategy is never long GBP_USD.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review gbpusd-ma12-boswijk-2001 --match yes` (or `--match no --note "..."`)
