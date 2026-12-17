# Historical Visual Chart Retrieval (FT-DINO) Weekly Long-Short (`chart-retrieval-ftdino-chen-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: When Price Charts Rhyme: Historical Visual Retrieval for Stock Return Prediction (Hui Chen, Haoyu Liu, Ke Wu, Dexin Zhou, 2026). https://arxiv.org/abs/2611.23723
- Found by: arxiv (`arxiv:2611.23723`); text used: arXiv HTML (https://arxiv.org/html/2611.23723), cut to the first 200,000 of 240,536 characters
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal needs a vision transformer fine-tuned on 1993-1999 CRSP OHLCV chart images and a library of about 24 million historical stock charts searched for nearest neighbours. The engine offers only 700 sessions of daily adjusted closes, with no volume, no OHLC and no trained model from outside the price window.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 6.37, annual return: 0.85, annual vol: None
- Where: Table 3, FT-DINO, K=1,000, equal-weighted decile 10 minus decile 1, weekly, 2001-2025, gross of costs. After costs (Table 7, Net cost R5): 55% per year, Sharpe 4.12. Capped value-weighted: 28% per year, Sharpe 2.38.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review chart-retrieval-ftdino-chen-2026 --match yes` (or `--match no --note "..."`)
