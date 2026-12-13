# Beta-Sorted Long-Short on a Nontraded Volatility Factor (VIX Innovations) (`nontraded-vix-beta-ls-andriollo-2026`)

- Outcome: **published** on 2026-12-13 (AI-generated, unverified)
- Paper: Misspecification and Weak Identification in the Nontraded Factor Zoo (Amedeo Andriollo, Cesare Robotti, Giulio Rossetti, Xinyi Zhang, 2026). https://doi.org/10.2139/ssrn.7686448
- Found by: ssrn (`doi:10.2139/ssrn.7686448`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper is mainly a robustness test of nontraded-factor pricing, but it also forms tradable long-short portfolios sorted on stock betas to nontraded factors. One classic nontraded factor, aggregate volatility innovations, can be measured from the free ^VIX series, so we test a beta-sorted long-short on S&P 500 stocks as a low-confidence proxy. The abstract does not say which factors are in the paper, so the choice of VIX is ours.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align stock returns, SPY returns and VIX changes on common dates before each regression, and drop days where any of the three is missing. Solving the regressions in a vectorised way (for example with numpy lstsq for each stock) is fine. Quintile cutoffs: sort by VIX beta and take the floor(N/5) lowest and floor(N/5) highest stocks. If fewer than 25 stocks are eligible, hold nothing. On the first decision date, return weights as soon as 252 sessions of history are available. Include SPY and ^VIX in the returned weights with weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review nontraded-vix-beta-ls-andriollo-2026 --match yes` (or `--match no --note "..."`)
