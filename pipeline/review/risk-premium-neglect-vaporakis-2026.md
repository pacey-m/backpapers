# Risk Premium Neglect: Timing Stocks and Treasuries on Survey-Expected Policy Tightening (`risk-premium-neglect-vaporakis-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: Risk Premium Neglect in Bonds and Stocks (Peter Vaporakis, 2026). https://doi.org/10.2139/ssrn.7686101
- Found by: ssrn (`doi:10.2139/ssrn.7686101`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's predictive signal is professional forecasters' survey expectations of future policy rates (and their forecasts of yields and stock prices), which no free daily price series provides. The trade it implies, timing stocks and long Treasuries on survey-expected tightening, cannot be computed from Yahoo prices without replacing the paper's core variable with a market-rate proxy that would test a different idea.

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
      `python -m pipeline review risk-premium-neglect-vaporakis-2026 --match yes` (or `--match no --note "..."`)
