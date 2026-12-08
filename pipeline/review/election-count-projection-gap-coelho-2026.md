# Election-Night Count Projection vs Prediction-Market Price (`election-count-projection-gap-coelho-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: Reading the Count: Prediction Markets and Brazil's 2026 Presidential Election (Raphael Coelho, 2026). https://arxiv.org/abs/2611.00338
- Found by: arxiv (`arxiv:2611.00338`); text used: arXiv HTML (https://arxiv.org/html/2611.00338)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's tradable idea is to buy the election-winner contract on Kalshi or Polymarket when a live projection of the vote count gives a much higher probability than the market price. That needs minute-level prediction-market prices and live electoral-count data, and no free daily price series provides either.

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
      `python -m pipeline review election-count-projection-gap-coelho-2026 --match yes` (or `--match no --note "..."`)
