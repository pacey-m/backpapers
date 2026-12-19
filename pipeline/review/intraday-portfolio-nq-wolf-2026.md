# Intraday Nasdaq-100 First-Hour Momentum (proxy for an undisclosed day-trading portfolio) (`intraday-portfolio-nq-wolf-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Can Day Trading be Profitable? (Luca Wolf, 2026). https://doi.org/10.2139/ssrn.7799867
- Found by: ssrn (`doi:10.2139/ssrn.7799867`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper keeps its five rules secret, so no exact test is possible. A generic, well-known intraday momentum rule on a Nasdaq-100 ETF can still test the idea of an intraday, index-uncorrelated strategy, though only as a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 09:30 bar open and the 10:30 bar close of the current session. If bars are missing, stay flat. Always flat at close-1 so no overnight position is carried.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review intraday-portfolio-nq-wolf-2026 --match yes` (or `--match no --note "..."`)
