# Bitcoin One-Day Momentum (`social-signals-bitcoin-garcia-2015`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Social signals and algorithmic trading of Bitcoin (David García, Frank Schweitzer, 2015). https://doi.org/10.1098/rsos.150288
- Found by: openalex (`doi:10.1098/rsos.150288#bitcoin-one-day-momentum`); text used: full text (https://arxiv.org/html/1506.01513), read in memory, references and proofs removed (9,933 characters)
- One of several strategies in this paper: Bitcoin one-day momentum: Daily BTC/USD technical benchmark tested by the authors: predict that the next day's price change has the same sign as today's, buying on a rise and selling or shorting for one day on a fall.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define a daily Bitcoin momentum strategy among their technical benchmarks, give the trading simulation in full (long, flat and one-day short), and report its Sharpe ratio. It needs only daily BTC/USD prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.9146, annual return: None, annual vol: None
- Where: Table 1, Momentum column: annualised Sharpe ratio (365 days, zero risk-free rate) of BTC/USD trading over the leave-out period after January 2014. The table does not state a trading cost.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2, technical strategies); our own choice: The 24:00 UTC daily close matches the paper's 23:59 GMT daily closing price.
- Rule 2: found in the paper (Section 5, Trading based on predictions)
- Rule 3: found in the paper (Section 5, Trading based on predictions)
- Rule 4: found in the paper (Section 5, Trading based on predictions)
- Rule 5: found in the paper (Section 5, Trading based on predictions and Algorithm 1)
- Rule 6: found in the paper (Section 5, Trading based on predictions)

## Notes from extraction to coding
Use one bar per UTC day and decide at "close"; the order then fills at the next day's open. The position can be computed without stored state. Let s_t be today's sign and p the most recent non-zero sign before today within the history. If s_t = +1, the weight is +1. If s_t = -1, the weight is 0 when p = +1 and -1 otherwise. If s_t = 0, the weight is +1 when p = +1 and 0 otherwise. If there is no earlier non-zero sign, treat the strategy as holding no Bitcoin, as the paper's trader starts in dollars. Return the target weight on every decision day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review social-signals-bitcoin-garcia-2015 --match yes` (or `--match no --note "..."`)
