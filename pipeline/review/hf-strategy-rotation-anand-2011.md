# Tactical Rotation Across Hedge Fund Styles by Probability of Positive Returns (`hf-strategy-rotation-anand-2011`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Importance of Tactical Strategy Allocation onFund-of-Hedge-Funds Allocations (Gaurav Anand, Thomas Maier, Iliya Kutsarov, Marcus Storr, 2011). https://doi.org/10.3905/jwm.2011.14.2.049
- Found by: openalex (`doi:10.3905/jwm.2011.14.2.049`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract argues for tactically rotating among hedge fund strategies according to their probability of delivering positive returns, which can be loosely tested with liquid alternative ETFs as strategy proxies. The exact allocation rule is not given, so this is a low-confidence test based on our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
505 closes give 484 overlapping 21-session returns. Require 505 non-missing closes in the trailing 505 rows; do not forward-fill across a missing history. If fewer than three ETFs are eligible, each eligible selected ETF still gets exactly 1/3 and the rest stays in cash. If none are eligible, return all zero weights. FTLS started in September 2014, so it becomes eligible in about September 2016, before the backtest starts.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hf-strategy-rotation-anand-2011 --match yes` (or `--match no --note "..."`)
