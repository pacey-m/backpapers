# UAV Defense Basket Timed by NASDAQ, Dollar and Oil Momentum (`uav-macro-timing-surmen-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Innovation, Geopolitical Risk, and Trade-Related Macro-Financial Conditions in Unmanned Aerial Vehicle Equity Pricing: Panel Evidence from 2018-2025 (Yunus Emre Sürmen, Hüseyin Çetin, 2026). https://doi.org/10.51534/tiha.1969859
- Found by: openalex (`doi:10.51534/tiha.1969859`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is an explanatory panel regression, not a trading rule, but its short-run findings (UAV stocks rise with NASDAQ and Brent and fall with the dollar) can be turned into a simple monthly macro-momentum timing rule on a UAV stock basket, built from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are on a fixed 10% per stock, not renormalised. Signal tickers always have weight 0. UUP has traded since 2007, so the warm-up is fine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review uav-macro-timing-surmen-2026 --match yes` (or `--match no --note "..."`)
