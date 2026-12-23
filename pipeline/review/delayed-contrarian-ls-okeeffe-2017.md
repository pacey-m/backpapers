# Delayed Medium-Term Contrarian Long-Short (Winner-Loser Reversal) (`delayed-contrarian-ls-okeeffe-2017`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: The winner-loser anomaly: recent evidence from Greece (Cormac O’Keeffe, Liam A. Gallagher, 2017). https://doi.org/10.1080/00036846.2017.1293786
- Found by: openalex (`doi:10.1080/00036846.2017.1293786`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a medium-term contrarian winner-loser strategy that uses only past stock returns, so it can be tested on S&P 500 members. Formation length, quartile weights and the delayed start are filled in by assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip stocks with missing prices at t-126 or t-378. Require at least 20 valid stocks, otherwise hold no positions. Use quartile counts of at least 1 per leg.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review delayed-contrarian-ls-okeeffe-2017 --match yes` (or `--match no --note "..."`)
