# Kolmogorov-Arnold Network Stock Return Forecast Long-Short (KAPM) (`kapm-kan-factor-zoo-liu-2026`)

- Outcome: **not_replicable** on 2026-12-06 (AI-generated, unverified)
- Paper: The Hidden Structure of the Factor Zoo: When Asset Pricing Meets Kolmogorov-Arnold (Peng Liu, Mengyu Wang, Youyou Xu, Hong Zhang, 2026). https://arxiv.org/abs/2611.41373
- Found by: arxiv (`arxiv:2611.41373`); text used: arXiv PDF (https://arxiv.org/pdf/2611.41373), read in memory
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy sorts stocks on forecasts from a Kolmogorov-Arnold Network. The network is trained on 152 firm characteristics, most of them accounting-based, interacted with four macro state variables, over an expanding window that starts in 1957. Free daily prices cannot supply these inputs, and the engine's roughly 700-session window cannot supply that training history.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.38, annual return: 0.2019, annual vol: 0.135
- Where: Table 1, Panel A (value-weighted), KAPM8 10-1 high-minus-low portfolio, out of sample 1987-2023, excluding micro and nano caps. The equal-weighted version (Panel B) reports Sharpe 1.68, return 22.13%, vol 12.21%. The three-factor KAPM3 version (Table 4) reports Sharpe 1.43 VW and 1.78 EW, but its factor selection uses full-sample posterior evidence.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review kapm-kan-factor-zoo-liu-2026 --match yes` (or `--match no --note "..."`)
