# Weekday Effect Long Friday / Short Monday in MENA Country ETFs (`weekday-ls-mena-etfs-abdalla-2012`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Stock Return Seasonalities: Empirical Evidence from the Egyptian Stock Market (Suliman Zakaria, Suliman Zakaria Suliman Abdalla, 2012). http://irbrp.com/static/documents/March/2012/12.%20Suliman.pdf
- Found by: openalex (`title:stock return seasonalities empirical evidence from the egyptian stock market`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper only has an abstract, and it finds no day-of-week effect in Egypt. The closest tradable test is the standard weekday pattern (weak Monday, strong Friday) applied to US-listed MENA country ETFs, since no Egyptian ETF is available for the period.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Each ETF has to have prices since 2022-12-22 or earlier; both launched in 2010. Positions: Wednesday decision long (+0.5 each), Thursday decision short (-0.5 each), all other weekdays flat. Return the full target weights on every decision date. The engine's fill timing (next-session close) means the Wednesday weight captures Friday's return and the Thursday weight captures Monday's return.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekday-ls-mena-etfs-abdalla-2012 --match yes` (or `--match no --note "..."`)
