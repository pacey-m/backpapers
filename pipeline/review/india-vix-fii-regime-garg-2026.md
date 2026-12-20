# India VIX Regime Timing of India Equity ETF (FII Flow Deterrence) (`india-vix-fii-regime-garg-2026`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Impact of DIIs, Volatility, GDP growth and Sustainability Metrics on FII Flows in India (Radhika Garg, Asha Kumari, 2026). https://journalskart.com/journals/dias-technology-review/article/view/1351
- Found by: openalex (`title:impact of diis volatility gdp growth and sustainability metrics on fii flows in india`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's only market-tradable finding is that higher India VIX deters foreign capital (negative FII flow link). It can be tested as a VIX-regime long/short rule on an India equity ETF using free daily prices. Flow, SDG and GDP data are not needed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
INDA trades on US sessions; align ^INDIAVIX by forward-filling onto INDA's session dates. Warm-up needs 120 VIX observations. Weights are only +1, -1 or unchanged. ^INDIAVIX weight must be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review india-vix-fii-regime-garg-2026 --match yes` (or `--match no --note "..."`)
