# Friday Insider Purchases vs Monday Insider Sales (`insider-weekday-ma-2026`)

- Outcome: **not_replicable** on 2026-12-06 (AI-generated, unverified)
- Paper: Weekday timing and the predictive content of insider trades (Yun Ma, Yawen Cheng, 丁悦曦, Kunran Fu, Yuejia Zhou, 2026). https://doi.org/10.1080/13504851.2026.2771532
- Found by: openalex (`doi:10.1080/13504851.2026.2771532`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The signal is the weekday on which corporate insiders make open-market purchases or sales. That requires insider transaction filings (SEC Form 4), which no free daily price series provides or can approximate. The paper does describe a tradable idea, so it is listed for reference.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review insider-weekday-ma-2026 --match yes` (or `--match no --note "..."`)
