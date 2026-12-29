# Trust-Conditioned MAX Lottery Spread on Nasdaq Stocks (`trust-conditioned-max-bradrania-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Trust and lottery-related anomalies (Reza Bradrania, Ya Gao, 2026). https://doi.org/10.1016/j.iref.2026.106078
- Found by: openalex (`doi:10.1016/j.iref.2026.106078`); text used: full text (https://arxiv.org/pdf/2611.27020), read in memory, references and proofs removed (12,016 characters), cut to the first 200,000 of 255,958 characters
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy is the MAX lottery spread restricted to Nasdaq firms whose headquarters region has relatively high social trust. It needs each firm's headquarters state and World Values Survey trust answers, and our price data holds neither.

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
      `python -m pipeline review trust-conditioned-max-bradrania-2026 --match yes` (or `--match no --note "..."`)
