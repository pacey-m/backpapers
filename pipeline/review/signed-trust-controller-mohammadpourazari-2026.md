# Signed Safe/Follow/Reverse Controller for Untrusted Return Predictions (`signed-trust-controller-mohammadpourazari-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: Safe Portfolio Learning from Untrusted Predictions: Signed Trust, Abstention, and Cross-Universe Polarity Failure (Amirhossein MohammadpourAzari, Mohammad Zarei, MohammadAmin Fazli, 2026). https://arxiv.org/abs/2611.04826
- Found by: arxiv (`arxiv:2611.04826`); text used: arXiv HTML (https://arxiv.org/html/2611.04826)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper describes a tradable controller, but its signal is a walk-forward Ridge regression on 40 features, 23 of which are technical and lagged accounting variables. The accounting data, and the high/low data behind ADX and ATR, are not in the engine. The 'Safe' anchor is built from a conservative gradient the paper does not specify, so neither the signal nor the base portfolio can be rebuilt from closing prices alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.803, annual return: 0.1388, annual vol: 0.1828
- Where: Table 4 (82-stock frozen holdout, 5 bp cost), primary Legacy Full-Ridge Reverse specification, 2017-2025. This is the fixed-orientation overlay, not the full adaptive controller, which is reported only relative to Safe (Table 8).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review signed-trust-controller-mohammadpourazari-2026 --match yes` (or `--match no --note "..."`)
