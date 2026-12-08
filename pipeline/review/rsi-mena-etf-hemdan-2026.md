# RSI Oversold/Overbought Rule on MENA Country ETFs (`rsi-mena-etf-hemdan-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Testing Weak-Form Market Efficiency in MENA Equity Markets: Evidence from Traditional Econometrics and Machine Learning Approaches (Mostafa Mohamed Hemdan, 2026). https://doi.org/10.64190/abj.2026.82
- Found by: openalex (`doi:10.64190/abj.2026.82`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes an RSI technical trading rule on MENA equity indices, and the RSI can be computed from daily prices of US-listed MENA country ETFs. The Random Forest part needs a trained machine-learning model the engine cannot run, so only the RSI rule is tested, as a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
KSA starts in September 2015; EIS, QAT and UAE are older. All tickers therefore have history before the 2016 warm-up. Track each ETF's held/not-held state from the current positions the engine provides (weight > 0 means held). At the first decision, all ETFs start in cash. An ETF is entered only when its current RSI is below 30, never on past signals. If avg_loss is 0, set the RSI to 100. If both average gain and average loss are 0, set it to 50. Skip any ETF with fewer than 15 valid closes. On days with no change in state, return 'no change' or the same weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rsi-mena-etf-hemdan-2026 --match yes` (or `--match no --note "..."`)
