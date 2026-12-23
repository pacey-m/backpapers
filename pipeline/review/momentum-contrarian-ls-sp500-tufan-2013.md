# Long-Short Price Momentum on S&P 500 Stocks (Behavioral Finance Review) (`momentum-contrarian-ls-sp500-tufan-2013`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: DAVRANIŞSAL FİNANS MODELLERİ, ETKİN PİYASA HİPOTEZİ VE ANOMALİLERİNE İLİŞKİN BİR DEĞERLENDİRME (Cenk Tufan, Reyhan SARIÇİÇEK, 2013). https://dergipark.org.tr/en/pub/trakyasobed/article/326178
- Found by: openalex (`title:davranissal finans modelleri etkin piyasa hipotezi ve anomalilerine iliskin bir degerlendirme`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It concludes that momentum and contrarian strategies are the most favoured, and a price-only long-short momentum rule on S&P 500 members implements that. All details are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with missing prices in the window. If fewer than 50 stocks are valid, hold no positions. Weights are equal within each leg: +1/n_long and -1/n_short.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-contrarian-ls-sp500-tufan-2013 --match yes` (or `--match no --note "..."`)
