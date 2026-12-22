# Size Characteristic Spread: Long IWM, Short IWB (`size-characteristic-spread-iwm-iwb-daniel-2012`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Testing Factor-Model Explanations of Market Anomalies (Kent Daniel, 2012). https://doi.org/10.1561/104.00000003
- Found by: openalex (`doi:10.1561/104.00000003#size-characteristic-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: Size characteristic spread: Monthly dollar-neutral long IWM (Russell 2000) and short IWB (Russell 1000) at +0.5/-0.5, capturing the size characteristic premium.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The size characteristic premium can be tested as a monthly dollar-neutral spread between Russell 2000 and Russell 1000 ETFs, which is distinct from the paper's main value-characteristic entry. Only the abstract was available, so the details are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return fixed weights {IWM: 0.5, IWB: -0.5} on each monthly decision date, including the first one.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review size-characteristic-spread-iwm-iwb-daniel-2012 --match yes` (or `--match no --note "..."`)
