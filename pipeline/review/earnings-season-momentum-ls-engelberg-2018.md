# Earnings-Season-Only Momentum Long-Short (Anomalies and News proxy) (`earnings-season-momentum-ls-engelberg-2018`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Anomalies and News (JOSEPH ENGELBERG, R. David McLean, Jeffrey Pontiff, 2018). https://doi.org/10.1111/jofi.12718
- Found by: openalex (`doi:10.1111/jofi.12718`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. The paper's news and earnings days cannot be identified from prices, so I test a price-only proxy: a long-short S&P 500 anomaly portfolio held only during earnings-season windows, when the paper finds anomaly returns are concentrated.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Window membership is by calendar date of the decision session. Weights are held between decisions (return 'no change'), and stocks that leave the index while held should be dropped without redistributing weight. Skip stocks with fewer than 253 sessions of history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review earnings-season-momentum-ls-engelberg-2018 --match yes` (or `--match no --note "..."`)
