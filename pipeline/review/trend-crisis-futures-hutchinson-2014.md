# Diversified Futures Trend Following (CTA Core Strategy) (`trend-crisis-futures-hutchinson-2014`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Is This Time Different? Trend-Following and FinancialCrises (Mark C. Hutchinson, John J. O’Brien, 2014). https://doi.org/10.3905/jai.2014.17.2.082
- Found by: openalex (`doi:10.3905/jai.2014.17.2.082`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a core trend-following strategy on diversified futures (the CTA strategy). It can be implemented as time-series momentum on CME futures across asset classes, with the standard 12-month signal and volatility scaling assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use futures returns from the back-adjusted series. Weights are signed notional fractions of NAV. If fewer than 252+1 sessions are available for a market, give it zero weight. Divide by N=20 regardless of how many markets are active.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review trend-crisis-futures-hutchinson-2014 --match yes` (or `--match no --note "..."`)
