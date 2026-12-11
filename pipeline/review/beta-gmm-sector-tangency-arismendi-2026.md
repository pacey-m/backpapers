# Beta-GMM Risk-Premium Tangency Portfolio on Sector ETFs (`beta-gmm-sector-tangency-arismendi-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: The Efficiency vs. Pricing Accuracy Tradeoff in GMM Estimation of Multifactor Linear Asset Pricing Models (Juan Arismendi-Zambrano, Massimo Guidolin, Martin Lozano, 2026). https://doi.org/10.1080/07350015.2026.2743244
- Found by: openalex (`doi:10.1080/07350015.2026.2743244`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper is mainly about econometric method, but the abstract describes an out-of-sample trading application. Expected returns come from betas times risk premia estimated by Beta-GMM, and these feed mean-variance portfolios. That can be approximated with sector ETFs and ETF-based factor proxies using daily prices only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use numpy least squares (lstsq) for both passes. If fewer than 504 sessions are available at a decision date, use all available sessions, provided there are at least 252 returns; otherwise return all-zero weights. Drop rows containing any NaN across the 14 tickers before computing returns. Invert Sigma with numpy.linalg.solve; if Sigma is singular, add 1e-10 times the identity matrix. The scaling to gross exposure 1 keeps the sign of each weight, so the net exposure may differ from 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review beta-gmm-sector-tangency-arismendi-2026 --match yes` (or `--match no --note "..."`)
