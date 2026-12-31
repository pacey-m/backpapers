# January Effect Applied to African Equities (`weekend-effect-africa-kuria-2013`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Stock Market Anomalies: A Study of Seasonal Effects on Average Returns of Nairobi Securities Exchange (Allan Muchemi Kuria, George Kamau Riro, 2013). https://datakata.files.wordpress.com/2015/09/allan-muchemi-kuria-dan-dr-george-kamau-riro-2013.pdf
- Found by: openalex (`title:stock market anomalies a study of seasonal effects on average returns of nairobi securities exchange#january-effect-on-african-equities`); text used: full text (https://datakata.files.wordpress.com/2015/09/allan-muchemi-kuria-dan-dr-george-kamau-riro-2013.pdf), read in memory, references and proofs removed (5,939 characters)
- One of several strategies in this paper: January effect on African equities: Hold an African equity ETF (AFK) only during January, the month the authors report as having the highest Nairobi returns, which they link to tax-loss selling in December; cash for the rest of the year, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper reports that Nairobi returns are highest in January, links this to December tax-loss selling and suggests investors time trades on such patterns. A January-only holding rule needs only daily prices, although an African equity ETF is a loose proxy for the Nairobi market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.0, p. 213); our own choice: AFK as the instrument; long-only at 100% of NAV
- Rule 2: found in the paper (Section 5.0, p. 213); our own choice: entry and exit at the month-end closes, and the daily decision logic
- Rule 3: found in the paper (Section 5.0, p. 214); our own choice: holding cash outside January

## Notes from extraction to coding
Compute n from the decision date alone: the next weekday, ignoring holidays. The last weekday of a month is the last Monday-to-Friday date in that month, which matches the NYSE's last session for December and January. The rule is state-based, so the first decision needs no special handling: if the backtest starts inside January, it enters at once. Return the target on every call, or 'no change' when it equals the current position. No price lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekend-effect-africa-kuria-2013 --match yes` (or `--match no --note "..."`)
