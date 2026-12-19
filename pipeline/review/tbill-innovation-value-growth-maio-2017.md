# T-Bill Rate Innovation Value-vs-Growth Tilt (`tbill-innovation-value-growth-maio-2017`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Short-Term Interest Rates and Stock Market Anomalies (Paulo F. Maio, Pedro Santa-Clara, 2017). https://doi.org/10.1017/s002210901700028x
- Found by: openalex (`doi:10.1017/s002210901700028x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. The paper explains value and equity-duration anomalies with the short-term rate innovation, so I implemented a tradable proxy: a value-minus-growth ETF spread tilted by the direction of T-bill yield innovations.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last session of each month for ^IRX and ignore NaNs by forward-filling. IWD and IWF are traded at the next-session close per the engine. Gross exposure is 1.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tbill-innovation-value-growth-maio-2017 --match yes` (or `--match no --note "..."`)
