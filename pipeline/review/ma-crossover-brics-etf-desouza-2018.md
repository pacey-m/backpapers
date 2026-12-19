# Moving-Average Crossover on BRICS Country ETFs (`ma-crossover-brics-etf-desouza-2018`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Examination of the profitability of technical analysis based on moving average strategies in BRICS (Matheus José Silva de Souza, Danilo Guimarães Franco Ramos, Marina Garcia Pena, Vinícius Amorim Sobreiro, Herbert Kimura, 2018). https://doi.org/10.1186/s40854-018-0087-z
- Found by: openalex (`doi:10.1186/s40854-018-0087-z`); text used: open-access PDF (https://jfin-swufe.springeropen.com/track/pdf/10.1186/s40854-018-0087-z), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core rule is a short/long moving-average crossover. BRICS single stocks are not available, so I test it on BRICS country ETFs, which daily prices can do.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are 0.25 per ETF when SMA20 > SMA100 on the decision day, else 0. Use simple rolling means on adjusted closes. Handle NaNs by giving weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-crossover-brics-etf-desouza-2018 --match yes` (or `--match no --note "..."`)
