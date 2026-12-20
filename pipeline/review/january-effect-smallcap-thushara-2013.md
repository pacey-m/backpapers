# January Effect in Small-Cap Stocks (Colombo paper, IWM proxy) (`january-effect-smallcap-thushara-2013`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: THE MONTH OF THE YEAR EFFECT: EMPIRICAL EVIDENCE FROM COLOMBO STOCK EXCHANGE (S.C. Thushara, Prabath Perera, 2013). https://doi.org/10.13140/2.1.2434.8169
- Found by: openalex (`doi:10.13140/2.1.2434.8169`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It reports a January effect and month-of-year seasonality in Colombo stocks. Colombo data is not available, so I test a long-in-January rule on IWM (US small caps), a liquid ETF with full history, since the January effect is classically a small-cap phenomenon.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decisions only. Target IWM weight is 1.0 when the decision date falls in December (position then covers January) and 0 otherwise. The January month-end decision sets the weight to 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-effect-smallcap-thushara-2013 --match yes` (or `--match no --note "..."`)
