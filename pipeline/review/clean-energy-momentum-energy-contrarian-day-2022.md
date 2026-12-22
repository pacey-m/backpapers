# Momentum in Clean Energy ETF, Contrarian Oversold Buying in Energy ETF (`clean-energy-momentum-energy-contrarian-day-2022`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Do Investment Strategies Matter for Trading Global Clean Energy and Global Energy ETFs? (Min-Yuh Day, Yensen Ni, Chinning Hsu, Paoyu Huang, 2022). https://doi.org/10.3390/en15093328
- Found by: openalex (`doi:10.3390/en15093328`); text used: open-access PDF (https://www.mdpi.com/1996-1073/15/9/3328/pdf?version=1651572259), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's buy signals (MA golden cross, KD cross, stochastic K<=20, RSI<=30) use only daily closes of ICLN and IXC, so they can be turned into entry/hold-N-days rules. The paper reports only mean holding-period returns, so the holding length and several indicator parameters are our choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Indicators use closes only. Warm up K and D from the start of the available history (starting at 50). Track each sleeve's entry date and exit after 100 sessions. On days with no action return no change. Each sleeve's weight is 0.5 while held, otherwise 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review clean-energy-momentum-energy-contrarian-day-2022 --match yes` (or `--match no --note "..."`)
