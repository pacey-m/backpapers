# Twitter Sentiment and Activity Peaks in Brazilian Stocks (`twitter-sentiment-brazil-adr-tufureti-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: BEYOND THE FEED: THE RELATIONSHIP BETWEEN TWITTER AND THE BEHAVIOR OF BRAZILIAN STOCKS (BEATRIZ AMARAL TUFURETI, Joyce Menezes da Fonseca Tonin, Julyerme Matheus Tonin, 2026). https://doi.org/10.22561/3h52gt82
- Found by: openalex (`doi:10.22561/3h52gt82`); text used: full text (https://revistas.face.ufmg.br/contabilidadevistaerevista/article/download/9244/4427), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is built from the text and daily count of Portuguese-language tweets, scored by a commercial language model, and our price data holds neither. The full paper is an event study that proposes no explicit trading rule and backtests no portfolio.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review twitter-sentiment-brazil-adr-tufureti-2026 --match yes` (or `--match no --note "..."`)
