# Daily Cross-Sectional Crypto Contrarian (Quintile Long-Short) (`crypto-xs-contrarian-han-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Sparse Autoencoders as Implicit Diversification Regularisers for Cross-Sectional Cryptocurrency Returns (Weijia Han, Lisha Qu, 2026). https://arxiv.org/abs/2610.39205
- Found by: arxiv (`arxiv:2610.39205`); text used: arXiv HTML (https://arxiv.org/html/2610.39205)
- Model: claude-opus-5-5
- Decision: replicate. The paper's best performer, the naive daily cross-sectional contrarian in crypto, needs only daily closes. It can be tested on a set of Yahoo crypto pairs. The SAE overlay needs a 433-asset panel and a trained network, and the paper shows it adds no Sharpe over the naive rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 4.74, annual return: None, annual vol: None
- Where: Section 4.2, paragraph 'Money-scale Sharpe and missing-return sensitivity': mean pre-cost raw-return (money-unit) Sharpe of the naive equal-weighted quintile contrarian over the five-fold crypto walk-forward, assuming same-close entry. The rank-scale Sharpe in Table 1 (static test split) is 6.20.

## Notes from extraction to coding
Signal needs only 2 days of history. Break ranking ties deterministically by ticker order. If a coin has a NaN close on t or t-1, exclude it from ranking and give it weight 0. Return the full weight vector every day; no 'no change' handling is needed. If n would exceed half the eligible count, cap it at floor(eligible/2) so the long and short legs never overlap.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crypto-xs-contrarian-han-2026 --match yes` (or `--match no --note "..."`)
