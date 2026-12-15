# Beta Anomaly: Long Low-Beta, Short High-Beta S&P 500 Stocks (`beta-spread-sp500-ince-2026`)

- Outcome: **published** on 2026-12-15 (AI-generated, unverified)
- Paper: Persistent Mispricing and the Beta Anomaly (Baris Ince, Christian Schlag, 2026). https://doi.org/10.2139/ssrn.7828261
- Found by: ssrn (`doi:10.2139/ssrn.7828261`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a high-minus-low beta portfolio (the beta anomaly) that can be built from daily prices of S&P 500 members. The sentiment-conditioning part cannot be tested with free data, so the unconditional long-low/short-high beta spread is implemented as a proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Ensure short leg scaling keeps sum of absolute weights at most 2 (cap the short scale at 1.5 if beta ratio is extreme). Use only stocks with a full valid window on the decision date. Beta values should be computed with vectorised pandas covariance against the market proxy series.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review beta-spread-sp500-ince-2026 --match yes` (or `--match no --note "..."`)
