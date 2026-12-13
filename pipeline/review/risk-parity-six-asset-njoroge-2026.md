# Six-Asset-Class Risk Parity (Price of Ignorance) (`risk-parity-six-asset-njoroge-2026`)

- Outcome: **published** on 2026-12-13 (AI-generated, unverified)
- Paper: Price of Ignorance (Paul Njoroge, 2026). https://doi.org/10.3905/jpm.2026.103
- Found by: openalex (`doi:10.3905/jpm.2026.103`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper compares risk parity with an estimated tangency portfolio across six asset classes. Risk parity is the recommended baseline and needs only the price covariance, so it can be tested on daily prices of six asset-class ETFs. Only the abstract is available, so every detail is an assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Require at least 252 daily returns before the first allocation; return no weights (cash) before that. Drop rows with any NaN within the window. If the covariance matrix is singular or the iteration does not converge, fall back to inverse-volatility weights normalised to sum to 1. Clip any tiny negative weights to 0 and renormalise.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review risk-parity-six-asset-njoroge-2026 --match yes` (or `--match no --note "..."`)
