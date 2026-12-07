# Anchored Macro-Regime All-Weather Allocation (`anchored-regime-allocation-allain-2026`)

- Outcome: **not_replicable** on 2026-12-06 (AI-generated, unverified)
- Paper: Anchored Identification of Market Regimes for Dynamic Asset Allocation (Antoine Allain, Florian Kogelbauer, 2026). https://arxiv.org/abs/2611.41189
- Found by: arxiv (`arxiv:2611.41189`); text used: arXiv HTML (https://arxiv.org/html/2611.41189)
- Model: claude-opus-5-5
- Decision: not_replicable. The signal is a four-state Student-t hidden Markov model fitted every month on decades of standardized macro-financial data from 1971 onward, guided by dated anchor months (1974, 2008, 2020, 2022). The engine shows at most about 33 months of history, which is too short even for the paper's 36-month standardization warm-up. Several inputs (credit OAS, SG Trend Index, the CPI-release proxy) are also not free Yahoo series.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.19, annual return: 0.0916, annual vol: None
- Where: Abstract and Section 5.1 ('All-weather allocation'): Student-t HMM with OACI-EM, score-weighted all-weather rule, net of 5 bps costs, Feb 1990 to Apr 2026, Sharpe with rf = 0. The annual return is the reported CAGR; maximum drawdown is 17.08%.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review anchored-regime-allocation-allain-2026 --match yes` (or `--match no --note "..."`)
