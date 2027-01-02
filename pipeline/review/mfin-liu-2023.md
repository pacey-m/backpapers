# Multi-Factor Inception Networks for Crypto Trading (`mfin-liu-2023`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Multi-Factor Inception: What to Do with All of These Features? (Tom Liu, Stefan Zohren, 2023). https://arxiv.org/abs/2307.13832
- Found by: arxiv (`arxiv:2307.13832`); text used: full text (https://arxiv.org/html/2307.13832), read in memory, references and proofs removed (6,004 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's main strategy is a trained neural network fed with on-chain, tweet and search-interest data, and its rule-based momentum and reversion strategies also take their signals from those alternative series. None of these signals can be computed from daily price data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.64, annual return: 0.242, annual vol: 0.138
- Where: Table 4, MFIN row: out-of-sample expanding-window tests from 2019 to early 2023, before transaction costs (Table 5 gives a Sharpe of 0.71 at 10 bps).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review mfin-liu-2023 --match yes` (or `--match no --note "..."`)
