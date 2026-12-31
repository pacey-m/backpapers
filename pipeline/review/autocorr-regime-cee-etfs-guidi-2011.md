# Day-of-the-Week Effect in Polish Equities (`autocorr-regime-cee-etfs-guidi-2011`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Weak-form Market Efficiency and Calendar Anomalies for Eastern Europe Equity Markets (Francesco Guidi, Rakesh Gupta, Suneel Maheshwari, 2011). https://doi.org/10.1177/097265271101000304
- Found by: openalex (`doi:10.1177/097265271101000304`); text used: full text (https://mpra.ub.uni-muenchen.de/21984/1/MPRA_paper_21984.pdf), read in memory, references and proofs removed (6,318 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's only concrete, dated trading signal is its day-of-the-week effect, which can be tested on Poland with a US-listed ETF. It has no rolling autocorrelation rule, so the earlier entry was wrong.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5, p. 12-13 (GARCH-M full sample)); our own choice: EPOL as proxy for the WIG index; long-or-cash form
- Rule 2: found in the paper (Section 5, p. 13 and Table 14); our own choice: Turning the significant weekdays into holding days
- Rule 3: our own choice: Cash on Tuesday and Wednesday, with no short position
- Rule 4: our own choice: Order timing to fit next-close execution
- Rule 5: our own choice: No additional filters or scaling

## Notes from extraction to coding
Universe is ['EPOL']. Use the weekday of the last date in the price history: weekday() in {1, 2, 3} (Tue, Wed, Thu) gives weight 1.0, and {0, 4} (Mon, Fri) gives 0.0. Do not try to predict holidays. No lookback or warm-up is needed. Returning the target on every session is fine, since trades only occur when it changes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review autocorr-regime-cee-etfs-guidi-2011 --match yes` (or `--match no --note "..."`)
