# Variance-Ratio-Gated Weekly Reversal (long-short S&P 500) (`vr-gated-weekly-reversal-adaramola-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Does the Stock Market Price Follow the Random Walk Hypothesis? Evidence from Selected Nigerian Firms (Anthony Olugbenga Adaramola, O. G. Obisesan, C. O. Owolabi, 2026). https://doi.org/10.67693/bjcr-f963xv6r
- Found by: openalex (`doi:10.67693/bjcr-f963xv6r`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper (abstract only) finds variance ratios below 1 and negative serial dependence in Nigerian stock returns, which implies short-horizon mean reversion. Nigerian stocks are not available, so this is tested as a market-neutral weekly reversal on S&P 500 stocks, restricted to stocks whose own variance ratio is below 1.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use overlapping 5-day log returns for the numerator variance (ddof=1). Drop stocks with NaN in the window. Quantile counts: round(0.2*N_eligible), at least 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vr-gated-weekly-reversal-adaramola-2026 --match yes` (or `--match no --note "..."`)
