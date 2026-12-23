# Bad-Times Dividend-Yield Proxy Timing on SPY (`regime-dyield-timing-gonzalo-2012`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Regime-Specific Predictability in Predictive Regressions (Jesús Gonzalo, Jean‐Yves Pitarakis, 2012). https://doi.org/10.1080/07350015.2011.652053
- Found by: openalex (`doi:10.1080/07350015.2011.652053`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes dividend-yield predictability that appears only in bad economic times. A price-only proxy can test this: go long the S&P 500 only when a bad-regime filter and a high-yield (cheapness) proxy both hold. Details are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes for the 10-month MA. Need at least 500 sessions of history for the ratio, otherwise hold 0. The weight is 1.0 or 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review regime-dyield-timing-gonzalo-2012 --match yes` (or `--match no --note "..."`)
