# Credit Spread Tightening Momentum (HYG vs Treasuries) (`credit-spread-momentum-clifford-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: Bond Spread Tightening, Capital Appreciation and Fixed-Income Valuation: A VAR-GARCH Analysis of Realized and Unrealized Capital Gains Comparative Assessment of Safe and Risky Bonds (10-Year and 20-Year Maturities) (Pedro Clifford, 2026). https://doi.org/10.2139/ssrn.7789238
- Found by: ssrn (`doi:10.2139/ssrn.7789238`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes credit-spread tightening and widening as a tradable momentum signal for corporate versus government bonds, so I implemented a spread-momentum rule with ETF proxies and low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hold the target weights between weekly decisions. If fewer than 100 sessions of history are available, hold cash. Use adjusted closes for the ratio.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review credit-spread-momentum-clifford-2026 --match yes` (or `--match no --note "..."`)
