# News Sentiment Momentum with CUSUM Filter for Tactical Asset Allocation (`news-sentiment-cusum-taa-uhl-2015`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: What’s in the News? Using News Sentiment Momentum for Tactical Asset Allocation (Matthias Uhl, Mads Pedersen, Oliver Malitius, 2015). https://doi.org/10.3905/jpm.2015.41.2.100
- Found by: openalex (`doi:10.3905/jpm.2015.41.2.100`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is momentum in a news-sentiment index built from about 100,000 news pieces per week, detected with a CUSUM filter. No free daily price series can supply or approximate that text-derived data.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Abstract only; information ratio about 0.8 against a benchmark, not a Sharpe ratio.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review news-sentiment-cusum-taa-uhl-2015 --match yes` (or `--match no --note "..."`)
