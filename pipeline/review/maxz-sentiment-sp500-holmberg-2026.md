# Max[Z] Consciousness-Based Sentiment Forecast of the S&P 500 (`maxz-sentiment-sp500-holmberg-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Does the novel market sentiment measure work? A preregistered out-of-sample replication (Ulf Holmberg, 2026). https://doi.org/10.1108/jes-10-2026-1160
- Found by: openalex (`doi:10.1108/jes-10-2026-1160`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core predictor, Max[Z], is derived from Global Consciousness Project random-number-generator network data, which no free daily price series can provide or approximate; the benchmark model's coefficients are also preregistered and not available from the abstract.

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
      `python -m pipeline review maxz-sentiment-sp500-holmberg-2026 --match yes` (or `--match no --note "..."`)
