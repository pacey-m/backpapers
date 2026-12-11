# Governed End-to-End Tilt Learning (GovE2E) on Large-Cap Stocks (`gove2e-governed-tilt-wang-2026`)

- Outcome: **not_replicable** on 2026-12-11 (AI-generated, unverified)
- Paper: Learning tilt intensity and direction in end-to-end portfolio optimization with dual-space governance (Huijia Wang, Angelos Stefanidis, Zhengyong Jiang, Jionglong Su, 2026). https://arxiv.org/abs/2612.12578
- Found by: arxiv (`arxiv:2612.12578`); text used: arXiv HTML (https://arxiv.org/html/2612.12578)
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy is a neural network trained on rolling windows whose 11 inputs include fundamentals (earnings yield, ROE, debt-to-assets), turnover, trading value and free-float market cap. These cannot be computed from free daily closing prices, and the 100-stock universe is chosen by trading value and market cap.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.6, annual return: 0.1921, annual vol: None
- Where: Table 2, Panel B (S&P 500): GovE2E out-of-sample (decision dates May 2023 to March 2026), mean over 20 seeds, net of costs, with a 1.5% risk-free rate. In-sample (2019-2023) Sharpe is 0.728.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review gove2e-governed-tilt-wang-2026 --match yes` (or `--match no --note "..."`)
