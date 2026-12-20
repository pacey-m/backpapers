# Volatility-Weighted Cross-Sectional Industry Momentum (`volweighted-xs-momentum-sectors-duplessis-2016`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Volatility Weighting Applied to Momentum Strategies (Johan du Plessis, Winfried George Hallerbach, 2016). https://doi.org/10.3905/jai.2017.19.3.040
- Found by: openalex (`doi:10.3905/jai.2017.19.3.040`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes cross-sectional momentum on US industry portfolios with own-volatility weighting, which can be tested with Select Sector SPDR ETFs using daily closes. Details are filled with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
XLC and XLRE are excluded because they launched after 2016. If fewer than 9 ETFs have data on the decision date, skip. Use pandas pct_change for daily returns.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review volweighted-xs-momentum-sectors-duplessis-2016 --match yes` (or `--match no --note "..."`)
