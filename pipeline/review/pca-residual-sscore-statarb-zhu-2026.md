# PCA Residual Reversal Statistical Arbitrage (Avellaneda-Lee s-score proxy) (`pca-residual-sscore-statarb-zhu-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Graph-Informed Deep Factor Model for Statistical Arbitrage (Evelyn Zhu, Mucheng Zhu, Brendan Martin, Mihai Cucuringu, 2026). https://arxiv.org/abs/2611.34209
- Found by: arxiv (`arxiv:2611.34209`); text used: arXiv HTML (https://arxiv.org/html/2611.34209)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's GIDF model needs a trained neural network, CRSP characteristics with volume, and FRED-MD macro data, none of which the engine has. The tradable core is the Avellaneda–Lee residual-reversal rule on factor-model residuals, and the paper uses a PCA version as its classical baseline. That can be tested on point-in-time S&P 500 prices, so I describe it as a loose proxy at low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 700-session history window but only the last 252 sessions for estimation. Persist the previous day's long/short sets between calls (return the new target weights; carry over holdings that have not hit the exit threshold). Rescale each side to 0.5 gross after updating. Drop NaN stocks. Use numpy eigh on the correlation matrix; residual regression can be done in one lstsq call for all stocks at once.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pca-residual-sscore-statarb-zhu-2026 --match yes` (or `--match no --note "..."`)
