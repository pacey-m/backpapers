# Accepted-Minus-Shunned Spread: Market vs Sin Stocks (`ams-sin-spread-statman-2016`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Classifying and Measuring the Performance of Socially Responsible Mutual Funds (Meir Statman, Denys Glushkov, 2016). https://doi.org/10.3905/jpm.2016.42.2.140
- Found by: openalex (`doi:10.3905/jpm.2016.42.2.140`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its tradable core is the accepted-minus-shunned (AMS) factor, which can be approximated by being long the broad market and short a basket of liquid sin-industry stocks (alcohol, tobacco, gambling, defense). The TMB factor needs social-responsibility scores that no price series provides, so it is not tested.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Static weights each month-end. Use available tickers only. BF-B uses a hyphen in Yahoo. Shorts rescale to -0.5 total if some are missing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ams-sin-spread-statman-2016 --match yes` (or `--match no --note "..."`)
