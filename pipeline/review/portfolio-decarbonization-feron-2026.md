# Dynamic Portfolio Decarbonization with Filtered Carbon and Transition Information (`portfolio-decarbonization-feron-2026`)

- Outcome: **not_replicable** on 2026-12-26 (AI-generated, unverified)
- Paper: Portfolio Decarbonization under Incomplete Carbon and Transition Information (Olivier Féron, Ruben Haalebos, 2026). https://arxiv.org/abs/2610.18332
- Found by: arxiv (`arxiv:2610.18332`); text used: arXiv HTML (https://arxiv.org/html/2610.18332), references and proofs removed (6,773 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper gives a dynamic portfolio rule, but it depends on firm-level carbon intensities and noisy carbon disclosures, which no free daily price series provides. It is illustrated only by simulating three hypothetical assets with assumed parameters, so ETF proxies would amount to inventing the strategy.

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
      `python -m pipeline review portfolio-decarbonization-feron-2026 --match yes` (or `--match no --note "..."`)
