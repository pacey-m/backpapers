# January Effect in Asian Country ETFs (Singapore, Taiwan, Hong Kong) (`january-effect-asia-etfs-chen-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Investigating Seasonal Anomalies in Asian Stock Market Prices: A Stochastic Dominance Approach (Weining Chen, Ya-Hui Hsueh, Yu-Ta Chen, Ching-Liang Chang, 2010). https://www.questia.com/library/journal/1P3-2043368091/investigating-seasonal-anomalies-in-asian-stock-market
- Found by: openalex (`title:investigating seasonal anomalies in asian stock market prices a stochastic dominance approach`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a January effect in Singapore, Taiwan and Hong Kong stocks. It can be tested as a long-only January rule on country ETFs, using the standard implementation since the details are unstated.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
State is determined by the decision date's calendar month: weight 1/3 each if the decision date is the last session of December, else 0. Since January's month-end resets to 0 and the engine holds weights between decisions, return explicit weights on every month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-effect-asia-etfs-chen-2010 --match yes` (or `--match no --note "..."`)
