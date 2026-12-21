# Friday the 13th Short in Precious Metals Futures (`friday-13th-precious-metals-auer-2015`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Superstitious seasonality in precious metals markets? Evidence from GARCH models with time-varying skewness and kurtosis (Benjamin Rainer Auer, 2015). https://doi.org/10.1080/00036846.2015.1011308
- Found by: openalex (`doi:10.1080/00036846.2015.1011308`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a calendar anomaly (Friday the 13th) in precious metals returns that can be traded directly with futures. The paper finds no negative effect, so the test is a short on those days, and out-of-sample results will show whether the hypothesised effect exists.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are applied at the decision date and execute at the next session's close. Entry is decided two sessions before the target Friday (so the trade fills at Thursday's close). The exit is decided on Thursday (fills at Friday's close). Identify target sessions by weekday == 4 and day == 13 in the NYSE session calendar. If entry and exit signals would overlap, there is nothing to handle, since Friday 13ths are at least a month apart.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review friday-13th-precious-metals-auer-2015 --match yes` (or `--match no --note "..."`)
