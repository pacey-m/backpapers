# Moving-Average Rule Gate Crypto Swing Basket (`ma-gate-crypto-swing-le-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: Evidence-Gated Self-Improvement in a Production Crypto Swing-Trading System: Rule Gates, Gradient Boosting, and an LLM Council (Minh Quang Le, 2026). https://doi.org/10.2139/ssrn.7690438
- Found by: ssrn (`doi:10.2139/ssrn.7690438`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its core tradable component is a moving-average rule gate for swing trades in crypto tokens, which daily crypto closes can test. The LightGBM models and LLM council cannot be replicated.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are 0.10 per open gate, and the cash remainder earns nothing. Skip coins with fewer than 30 closes. Crypto calendar, daily UTC closes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-gate-crypto-swing-le-2026 --match yes` (or `--match no --note "..."`)
