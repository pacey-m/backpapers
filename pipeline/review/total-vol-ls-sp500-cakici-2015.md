# Total Volatility Long-Short on S&P 500 (China predictability proxy) (`total-vol-ls-sp500-cakici-2015`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Cross-sectional stock return predictability in China (Nusret Cakici, Kalok Chan, Kudret Topyan, 2015). https://doi.org/10.1080/1351847x.2014.997369
- Found by: openalex (`doi:10.1080/1351847x.2014.997369`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Of the predictors it names (size, price, B/M, CF/P, E/P, total and idiosyncratic volatility, momentum), only the volatility ones can be built from daily prices, so I test a long-short total-volatility sort on S&P 500 members.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only members on the decision date and drop stocks with insufficient history. With fewer than 50 eligible stocks, hold cash. Quintile size = floor(n/5).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review total-vol-ls-sp500-cakici-2015 --match yes` (or `--match no --note "..."`)
