# Weekend (Monday) Effect Short on an African Equity ETF (`weekend-effect-africa-kuria-2013`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Stock Market Anomalies: A Study of Seasonal Effects on Average Returns of Nairobi Securities Exchange (Allan Muchemi Kuria, George Kamau Riro, 2013). https://datakata.files.wordpress.com/2015/09/allan-muchemi-kuria-dan-dr-george-kamau-riro-2013.pdf
- Found by: openalex (`title:stock market anomalies a study of seasonal effects on average returns of nairobi securities exchange`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It reports day-of-week and weekend effects on the Nairobi exchange, which gives a testable calendar rule. The previous ticker FM has no Yahoo data, so the rule now runs on EZA, a liquid African-market ETF used as a proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the weekday of the decision date. The second-to-last session of the week is normally Thursday; if Friday is a holiday it is Wednesday. At that decision return {EZA: -1.0}; at the last session of the week return {EZA: 0}; on other days return 0 (cash). Return the target weight dict each day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekend-effect-africa-kuria-2013 --match yes` (or `--match no --note "..."`)
