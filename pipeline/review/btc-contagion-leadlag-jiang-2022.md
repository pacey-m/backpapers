# Bitcoin-Led Contagion: Next-Day Altcoin Basket Following Bitcoin's Move (`btc-contagion-leadlag-jiang-2022`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Is there any correlation between digital currency price fluctuation? Based on the DCC-GARCH and wavelet coherence analysis (Song Jiang, Jie Zhou, Shuang Qiu, 2022). https://doi.org/10.1080/1331677x.2022.2134901
- Found by: openalex (`doi:10.1080/1331677x.2022.2134901`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/epdf/10.1080/1331677X.2022.2134901?needAccess=true&role=button)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is descriptive (DCC-GARCH and wavelet coherence), but its finding that Bitcoin leads other coins in the short term and ETH/XRP lead in the medium term can be turned into a lead-lag rule on free daily crypto prices. The test is a loose proxy built from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
BTC-USD is signal-only and its weight must be 0. On the first decision, or on exactly zero return with no prior weights, hold cash. The signal uses the last two closes only.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-contagion-leadlag-jiang-2022 --match yes` (or `--match no --note "..."`)
