# Long/Short SMA Timing with Small Fixed-Fraction Position Sizing (`sma-fraction-sizing-scholz-2012`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Size matters! How position sizing determines risk and return of technical timing strategies (Peter Scholz, 2012). https://www.econstor.eu/bitstream/10419/55526/1/685609758.pdf
- Found by: openalex (`title:size matters how position sizing determines risk and return of technical timing strategies`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes long/short simple moving-average timing with fixed-fraction position sizing, which can be built from daily prices. Only the abstract was available, so the exact specification is assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The signal is close versus its 200-session SMA on the back-adjusted series. If a back-adjusted price is non-positive, fall back to the sign of the 200-day return. Skip a market until it has 200 observations. Return weights of +/-0.20 for each market that is ready.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sma-fraction-sizing-scholz-2012 --match yes` (or `--match no --note "..."`)
