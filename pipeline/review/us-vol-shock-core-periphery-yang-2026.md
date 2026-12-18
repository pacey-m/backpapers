# US Volatility Shock: Long Core US, Short Periphery Markets (`us-vol-shock-core-periphery-yang-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Extreme shocks and multidimensional risk spillover across global stock markets: a multilayer network analysis (Ming-Yuan Yang, Yu-Jie Wang, Xin Wu, Yan-Rui Lei, 2026). https://doi.org/10.1080/00036846.2026.2776237
- Found by: openalex (`doi:10.1080/00036846.2026.2776237`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its tradable content is that the US core transmits volatility shocks and peripheral markets amplify them, so I test a regime rule that goes long the US and short non-US markets when US volatility is extreme. The rule is a loose proxy for the paper's network analysis.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need 21 + 500 sessions of SPY history (about 520, within the 700 limit). Compute the rolling 21-day std of daily returns for the last 500 windows and compare today's value to the 80th percentile of the previous 500 values. If there is not enough history, return all zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review us-vol-shock-core-periphery-yang-2026 --match yes` (or `--match no --note "..."`)
