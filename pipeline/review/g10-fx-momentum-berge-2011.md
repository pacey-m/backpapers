# G10 One-Month Currency Momentum (`g10-fx-momentum-berge-2011`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Currency Carry Trades (Travis J. Berge, Òscar Jordà, Alan M. Taylor, 2011). https://doi.org/10.1086/658309
- Found by: openalex (`doi:10.1086/658309#g10-currency-momentum`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w16491)
- One of several strategies in this paper: G10 currency momentum: At each month-end, go long each of the nine G10 pairs against the dollar whose price rose over the past month and short each that fell, in equal weights. This signal is based on our recollection of the paper's companion strategies, not on the supplied abstract.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A one-month momentum rule on the nine G10 dollar pairs needs only daily currency prices. It uses a different signal from a carry entry, but it rests on our recollection of the paper rather than on the supplied abstract.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take the previous month-end close as the last available row whose calendar month precedes that of the decision date. Do not use a fixed count of sessions. If there is no prior-month row for a pair, give it weight 0. Weights are in pair terms, so no sign flip is needed for USD-base pairs. Return a fresh full set of target weights at every month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review g10-fx-momentum-berge-2011 --match yes` (or `--match no --note "..."`)
