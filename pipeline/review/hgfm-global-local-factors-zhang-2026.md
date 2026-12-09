# Hierarchical Group Factor Model Tangency Portfolio (S&P 100, Industry Groups) (`hgfm-global-local-factors-zhang-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: A Hierarchical Group Factor Model with Characteristic-Driven Global and Local Factors (Jun Zhang, Yongqiang Wu, Dan Pu, Wei Lan, Guanhao Feng, 2026). https://doi.org/10.2139/ssrn.7704940
- Found by: ssrn (`doi:10.2139/ssrn.7704940`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's portfolio comes from an econometric factor model whose weights depend on firm characteristics (most likely accounting and valuation data) and on industry groups. Neither is available in the engine. It also needs a QMLE estimation the engine cannot reproduce from the abstract alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hgfm-global-local-factors-zhang-2026 --match yes` (or `--match no --note "..."`)
