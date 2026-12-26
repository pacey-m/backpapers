# January Effect in Currencies (AUD as the Home Currency) (`fx-january-kumar-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Do the calendar anomalies still exist? Evidence from Indian currency market (Satish Kumar, Rajesh Pathak, 2016). https://doi.org/10.1108/mf-05-2015-0146
- Found by: openalex (`doi:10.1108/mf-05-2015-0146#january-effect-in-currencies`); text used: abstract only (no open full text)
- One of several strategies in this paper: January effect in currencies: Hold USD, EUR, GBP and JPY long against the Australian dollar (standing in for the rupee), equal weights, during January and short during the other months, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The January effect is a pure calendar rule that can be tested on daily G10 currency pairs, with the Australian dollar standing in for the unavailable Indian rupee. It is a loose proxy, and it differs from the day-of-the-week entry in signal and holding horizon.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The weights depend only on the month of the decision date (month == 12 gives the long-foreign-currency basket, any other month the short one). No warm-up is needed; return target weights on every monthly call, including the first. The decision at the end of December 2017 should set up the January 2018 long position if the engine calls it. Mind the quote direction: AUD_USD and AUD_JPY have AUD as base, so their signs are opposite to EUR_AUD and GBP_AUD.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-january-kumar-2016 --match yes` (or `--match no --note "..."`)
