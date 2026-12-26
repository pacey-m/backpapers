# January Effect in Major Currencies against the Dollar (`january-fx-kumar-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Do the calendar anomalies still exist? Evidence from Indian currency market (Satish Kumar, Rajesh Pathak, 2016). https://doi.org/10.1108/mf-05-2015-0146
- Found by: openalex (`doi:10.1108/mf-05-2015-0146#january-effect-in-g10-currencies`); text used: abstract only (no open full text)
- One of several strategies in this paper: January effect in G10 currencies: Long a basket of EUR, GBP and JPY against USD during January and flat otherwise, using EUR_USD, GBP_USD and USD_JPY with monthly rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The January effect is a pure calendar signal that can be tested directly on daily G10 rates for EUR, GBP and JPY against the dollar. It is a different signal and horizon from a day-of-the-week rule, so it is not a near-copy of the main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Look only at the month of the decision date: if it is 12, return the three weights; otherwise return explicit zero weights (not 'no change'). No price history or warm-up is needed. If the first decision falls outside December, stay flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review january-fx-kumar-2016 --match yes` (or `--match no --note "..."`)
