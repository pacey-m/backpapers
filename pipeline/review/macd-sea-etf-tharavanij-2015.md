# MACD Crossover Long-Short on Southeast Asian Country ETFs (`macd-sea-etf-tharavanij-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Performance of technical trading rules: evidence from Southeast Asian stock markets (Piyapas Tharavanij, Vasan Siraprapasiri, Kittichai Rajchamaha, 2015). https://doi.org/10.1186/s40064-015-1334-7
- Found by: openalex (`doi:10.1186/s40064-015-1334-7`); text used: open-access PDF (https://springerplus.springeropen.com/counter/pdf/10.1186/s40064-015-1334-7), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The MACD signal-line crossover rule needs only closing prices, so it can be tested long-short on Southeast Asian country ETFs. The stochastic, DMI and OBV rules need highs, lows or volume, so they are not testable with this engine.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the EMAs over the whole available window (up to 700 sessions) from the first close, then take the latest values. Weight is +0.2 if MACD > signal, otherwise -0.2. Ignore tickers with fewer than 100 observations. Return the full target-weight vector every day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review macd-sea-etf-tharavanij-2015 --match yes` (or `--match no --note "..."`)
