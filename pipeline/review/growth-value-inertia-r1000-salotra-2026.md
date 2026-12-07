# Monthly Growth-Value Inertia Rotation (Russell 1000 ETFs) (`growth-value-inertia-r1000-salotra-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Inertia or Reversal? Cost-Aware Optimization of Growth–Value Rotation with Exchange-Traded Funds (Gourav Salotra, Eugene Pinsky, 2026). https://doi.org/10.3390/risks14110262
- Found by: openalex (`doi:10.3390/risks14110262`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The core rule, monthly growth-value inertia, needs only daily closes of the Russell 1000 growth and value ETFs, which have traded since 2000. Only the abstract is available, so the lookback and switching details are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes from the price window: the last available close in each calendar month. On the first decision, if there is no previous month-end close, hold IWB-equivalent exposure? No: simply hold 50% IWF and 50% IWD until a full month of history exists. If the two returns are exactly equal, keep the current holding (or IWD if none). Weights must always sum to 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review growth-value-inertia-r1000-salotra-2026 --match yes` (or `--match no --note "..."`)
