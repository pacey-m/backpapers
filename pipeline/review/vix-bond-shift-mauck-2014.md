# Shift from Stocks to Bond ETFs When the VIX Rises (`vix-bond-shift-mauck-2014`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: An Analysis of the Growth in the Fixed Income ETF Market (Nathan Mauck, 2014). https://doi.org/10.4172/2168-9458.1000130
- Found by: openalex (`doi:10.4172/2168-9458.1000130`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is mainly a descriptive study of fixed income ETF growth, but its finding that investors move into bond ETFs when the VIX rises implies a simple, testable stock-to-bond switching rule. It is a loose derivation from the abstract, not a strategy the author back-tested.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Get month-end VIX values by taking the last available ^VIX close within each calendar month of the history, forward-filling any missing value. The current decision date counts as this month's end. If there is no previous month-end VIX value or the current one is missing, hold nothing. Return explicit zero weights for the assets not held, and for ^VIX.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-bond-shift-mauck-2014 --match yes` (or `--match no --note "..."`)
