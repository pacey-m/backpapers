# Media Emotion Intensity Factor in Commodity Futures (`media-emotion-intensity-commodity-chi-2026`)

- Outcome: **not_replicable** on 2026-12-16 (AI-generated, unverified)
- Paper: Media Emotion Intensity And Commodity Futures Pricing (Yeguang Chi, Lina El-Jahel, Thanh Vu, 2026). https://doi.org/10.2139/ssrn.7827264
- Found by: ssrn (`doi:10.2139/ssrn.7827264`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a media emotion-intensity score computed from news text, and no free daily price series can reproduce or approximate it. The strategy is tradable in principle (a long-short commodity futures factor), but the data needed is a text-analytics news feed.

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
      `python -m pipeline review media-emotion-intensity-commodity-chi-2026 --match yes` (or `--match no --note "..."`)
