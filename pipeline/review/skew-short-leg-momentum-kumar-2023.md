# Skewness-Amplified Momentum Short Leg (price-only proxy) (`skew-short-leg-momentum-kumar-2023`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Skewness Sentiment and Market Anomalies (Alok Kumar, Mehrshad Motahari, Richard Taffler, 2023). https://doi.org/10.1287/mnsc.2023.4898
- Found by: openalex (`doi:10.1287/mnsc.2023.4898`); text used: open-access PDF (https://wrap.warwick.ac.uk/id/eprint/173411/1/WRAP-Skewness-sentiment-and-market-anomalies-Taffler-2023.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's full mispricing score needs accounting data, but momentum is one of its 11 anomalies and the skewness proxy MAXRET needs only daily prices. A long-short S&P 500 stock rule can therefore be built from prices alone, which is a loose proxy of the paper.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute momentum as close[-22]/close[-253]-1 using sessions up to the decision date. MAXRET is the max of the last 21 daily pct changes. Drop stocks with NaNs. Median MAXRET is taken across all eligible stocks, not only losers. Weights sum to +1 long and -1 short.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review skew-short-leg-momentum-kumar-2023 --match yes` (or `--match no --note "..."`)
