# Buy the Panic: Contrarian Long After VIX Closes Above 45 (`vix45-contrarian-fazio-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Predictive Signals from VIX Spikes: A Comparative Study of Linear, Logistic, and GARCH-Based Return Forecasting Models (Philip L Fazio, David Spohn, 2026). https://doi.org/10.20944/preprints202602.1048.v1
- Found by: openalex (`doi:10.20944/preprints202602.1048.v1`); text used: open-access PDF (https://www.preprints.org/frontend/manuscript/3a42b212752e8afd47d03d861e5ba402/download_pub), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's tradable core idea is a contrarian rule: buy equities after the VIX closes above 45, hold for about three months. This can be built from ^VIX (signal only) and SPY/ES futures. The regression, logit and GARCH machinery is not itself tradable, so the threshold rule is implemented as the paper's hypothesis 1.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track entry date and the last session with VIX>45. While in the position, if VIX>45 on any day, update the 'last trigger' date. Exit when 63 sessions have passed since the last trigger. Return None / no change on days with no action. ^VIX weight always 0. If VIX never exceeds 45 in a stretch, the strategy stays in cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix45-contrarian-fazio-2026 --match yes` (or `--match no --note "..."`)
