# Spectral Peer Factors from News Embeddings (`spectral-peer-factors-gawronsky-2026`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Beyond Sentiment: Common Risk Factors from Language-Model Representations (Marcus Gawronsky, Chun‐Sung Huang, 2026). https://doi.org/10.48550/arxiv.2612.33508
- Found by: openalex (`arxiv:2612.33508`); text used: arXiv HTML (https://arxiv.org/html/2612.33508)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper builds ten sector-neutral long-short equity portfolios whose weights come from optimal transport on language-model embeddings of prior-year news articles. No free daily price series can supply that text or the embedding pipeline. The paper also reports no priced premium for these factors.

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
      `python -m pipeline review spectral-peer-factors-gawronsky-2026 --match yes` (or `--match no --note "..."`)
