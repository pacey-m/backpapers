# State-Dependent Bond Risk Premium Timing (term spread, uncertainty-gated) (`state-dependent-bond-timing-borup-2020`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Predicting Bond Return Predictability (Daniel Borup, Jonas N. Eriksen, Mads Markvart Kjær, Martin Thyrsgaard, 2020). https://doi.org/10.1287/mnsc.2023.4713
- Found by: openalex (`doi:10.1287/mnsc.2023.4713`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It says bond return predictability is state dependent: stronger when economic activity is high and uncertainty is low. I built a simple price-based proxy: a term-spread signal on long versus short Treasury ETFs, gated by VIX as the uncertainty state. This is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop rows with NaN in ^TNX, ^IRX or ^VIX. If fewer than 500 sessions of history exist, hold flat. Signal tickers must keep weight 0. Yahoo ^IRX and ^TNX are quoted in percent yield (^TNX may be 10x in older data, but the 2015+ data is in percent).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review state-dependent-bond-timing-borup-2020 --match yes` (or `--match no --note "..."`)
