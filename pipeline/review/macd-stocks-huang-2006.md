# Yearly Re-fitted MACD Long-Short on Individual Large-Cap Stocks (`macd-stocks-huang-2006`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A TEST OF MACD TRADING STRATEGY (Bill X. Huang, Yong Soo Kim, 2006). https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/7584/etd2727.pdf
- Found by: openalex (`title:a test of macd trading strategy#re-fitted-macd-long-short-on-individual-large-cap-stocks`); text used: full text (https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/7584/etd2727.pdf), read in memory, references and proofs removed (3,746 characters)
- One of several strategies in this paper: Re-fitted MACD long-short on individual large-cap stocks: The paper's 24-12 learning/applying MACD crossover (long or short, parameters fitted separately per stock) applied to each Dow Jones Industrial Average component, for which S&P 500 members would stand in. Signals are checked daily and parameters are re-fitted yearly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state and test a long-or-short MACD rule with parameters re-fitted per stock on Dow components, and it needs only daily closes. It trades individual stocks rather than indices, so it is not a near-copy of the index entry, and S&P 500 members can stand in.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.4, source data); our own choice: S&P 500 members replace the Dow constituents.
- Rule 2: found in the paper (Section 3.7, out of sample test); our own choice: Excluding stocks without a complete two-year history and fitting mid-year joiners on the same two years.
- Rule 3: found in the paper (Section 3.1; seeding in Appendix C)
- Rule 4: found in the paper (Section 3.1; tie handling in Appendix C)
- Rule 5: found in the paper (Section 3.5, parameter bounds)
- Rule 6: found in the paper (Section 3.4 and Appendix C, Optimizer2); our own choice: A triple with no trade scores 0.
- Rule 7: found in the paper (Section 3.7; warm-up length in Appendix C, ApplyStrategy2)
- Rule 8: found in the paper (Section 3.4, Strategy 2)
- Rule 9: found in the paper (Section 3.7)
- Rule 10: our own choice: Equal weighting of all stocks into one portfolio is entirely our choice.

## Notes from extraction to coding
History: the 2018 fit uses 2016-01-04 to 2017-12-29 (about 503 sessions), so do not require 504 or more sessions before the first decision. Later in a year Y the code needs closes back to the start of Y-2 (up to about 756 sessions) unless the fitted parameters are cached, so request or keep enough history without delaying the 2018 start.

Caching: cache fitted triples by (year, ticker). The result depends only on the closes of Y-2 and Y-1, so this stays deterministic.

Speed: vectorise over triples and stocks. Precompute the 30 EMAs, then loop over days with state arrays of shape (3915, n_stocks) for the signal line, previous differences, position, entry price and compounded value. Do not loop in Python over stocks times triples.

State: the position on date t can be rebuilt statelessly as the direction of the latest crossover between the first session of Y and t.

Year end: the decision date is the last session of the year when the next weekday falls in the next calendar year. Return all zeros then.

Ties in rule 4: a repeated signal in the current direction changes nothing. If t-2 is not available, there is no signal.

N in rule 10 counts members that have parameters on the decision date, including those still flat. A member with a missing close during Y keeps its last state if possible, computing the EMAs on its available closes, and members that leave the index get zero.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macd-stocks-huang-2006 --match yes` (or `--match no --note "..."`)
