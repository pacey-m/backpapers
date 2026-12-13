# Reasoning-Model News Reading: Short the Stocks o3 Says to Avoid (`o3-news-avoid-decile-schmerling-2026`)

- Outcome: **not_replicable** on 2026-12-13 (AI-generated, unverified)
- Paper: Can AI Read the News? A Reasoning Model Spots the Stocks to Avoid (Chad Schmerling, 2026). https://doi.org/10.2139/ssrn.7801838
- Found by: ssrn (`doi:10.2139/ssrn.7801838`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The signal is a probability that OpenAI's o3 assigns after reading each stock's Reuters news stories from the previous day, so it needs news text and an LLM, which no free daily price series can supply. A pure-price proxy would test a different idea, such as gap reversal or post-event drift, not this paper's signal.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Abstract only: the one-day decile long-short portfolio has a six-factor alpha of 111% a year before costs (t = 4.0). No Sharpe ratio is reported.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review o3-news-avoid-decile-schmerling-2026 --match yes` (or `--match no --note "..."`)
