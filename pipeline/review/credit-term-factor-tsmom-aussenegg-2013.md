# Credit and Term-Slope Factor Spreads with 12-Month Time-Series Momentum (`credit-term-factor-tsmom-aussenegg-2013`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Common Factors in the Performance of European Corporate Bonds - Evidence before and after the Financial Crisis (Wolfgang Aussenegg, Lukas Götz, Ranko Jelic, 2013). https://doi.org/10.1111/eufm.12009
- Found by: openalex (`doi:10.1111/eufm.12009`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a risk-factor pricing model, not a trading rule. A tradable proxy is available: trade the two factor types it names (default-spread and term-slope) as ETF spreads, using a standard 12-month time-series momentum rule. This is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Monthly spread returns = ETF month-end-to-month-end returns differences. Cumulative 12m factor value = product of (1+spread return) over 12 months minus 1, or simply the sum; use the sum. Treat zero as -1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review credit-term-factor-tsmom-aussenegg-2013 --match yes` (or `--match no --note "..."`)
