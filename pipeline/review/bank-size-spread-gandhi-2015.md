# Small-Bank Minus Large-Bank Spread (`bank-size-spread-gandhi-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Size Anomalies in U.S. Bank Stock Returns (Priyank Gandhi, Hanno N. Lustig, 2015). https://doi.org/10.1111/jofi.12235
- Found by: openalex (`doi:10.1111/jofi.12235`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a long-short size spread within bank stocks (small and medium banks outperform the largest banks on a risk-adjusted basis). It can be approximated with bank ETFs: regional banks (KRE) against large money-center banks (KBWB).

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return weights only on month-end dates once both KRE and KBWB have valid prices. Weights are +0.5 KRE and -0.5 KBWB.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bank-size-spread-gandhi-2015 --match yes` (or `--match no --note "..."`)
