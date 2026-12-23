# QQQ Opening-Range Breakout Combined with Overnight Holding (`intraday-breakout-overnight-qqq-nozaki-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Time-Sharing Intraday Momentum and Overnight Anomalies on the Nasdaq-100: An Evaluation on Pre-2019 Data (Akihiro Nozaki, 2026). https://doi.org/10.5281/zenodo.25528851
- Found by: openalex (`doi:10.5281/zenodo.25528851`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes an intraday breakout plus overnight trades on QQQ, which can be approximated with intraday QQQ bars, but the sizing equations and the four overnight/multi-day trades are not given, so I implemented a simplified proxy of the two core components.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights persist between decisions unless changed. On the first day there is no overnight position. If bars are missing at the 10:00 decision (half-days), skip the day's breakout logic. On half-days (13:00 close), close-1 is 12:59, so use the actual close-1 if the framework supports it.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review intraday-breakout-overnight-qqq-nozaki-2026 --match yes` (or `--match no --note "..."`)
