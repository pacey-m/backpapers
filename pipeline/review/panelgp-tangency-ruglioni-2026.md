# PanelGP Tangency Portfolio on S&P 500 Stocks (`panelgp-tangency-ruglioni-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: PanelGP: A Probabilistic Factor Model for Asset-Return Panels (Andrea Ruglioni, Damir Filipovic, 2026). https://arxiv.org/abs/2611.04040
- Found by: arxiv (`arxiv:2611.04040`); text used: arXiv HTML (https://arxiv.org/html/2611.04040)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy needs a Gaussian-process factor model trained on about 137 firm characteristics (accounting data and volume, from WRDS/JKP) plus macro context variables, over 30+ years of S&P 500 history. Free daily closing prices cannot supply this, and a price-only proxy would not be the paper's strategy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.52, annual return: None, annual vol: None
- Where: Table 4, rolling (annually re-estimated) PanelGP RBF/RBF, H=5, tangency portfolio, net Sharpe at 10 bp cost (gross 1.90 in Table 3); S&P 500 1995-2024.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review panelgp-tangency-ruglioni-2026 --match yes` (or `--match no --note "..."`)
