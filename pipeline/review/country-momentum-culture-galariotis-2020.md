# International Country Momentum (Culture and EPU Study Baseline) (`country-momentum-culture-galariotis-2020`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Cultural dimensions, economic policy uncertainty, and momentum investing: international evidence (Emilios Galariotis, Konstantinos Karagiannis, 2020). https://doi.org/10.1080/1351847x.2020.1782959
- Found by: openalex (`doi:10.1080/1351847x.2020.1782959`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its core is international (country-level) momentum, which can be tested as a long-short on country ETFs. The cultural and policy-uncertainty conditioning needs external data, so it is left out and documented.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes. Lookback is 12 months back to 1 month back (about 252 and 21 sessions). Exclude tickers with insufficient history on a given date and take thirds of the remaining count (round down, at least 1 each side). Weights are +1/k and -1/k.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review country-momentum-culture-galariotis-2020 --match yes` (or `--match no --note "..."`)
