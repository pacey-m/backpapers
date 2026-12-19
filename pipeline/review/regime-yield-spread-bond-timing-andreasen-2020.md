# Regime-Dependent Yield Spread Timing of Long Treasuries (`regime-yield-spread-bond-timing-andreasen-2020`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: The Yield Spread and Bond Return Predictability in Expansions and Recessions (Martin Møller Andreasen, Tom Engsted, Stig V. Møller, Magnus Sander, 2020). https://doi.org/10.1093/rfs/hhaa107
- Found by: openalex (`doi:10.1093/rfs/hhaa107`); text used: open-access PDF (https://pure.au.dk/ws/files/297166385/predictabilityboomrecUpdate_v31_withNewTable4.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core finding is that the yield spread predicts monthly excess bond returns with a positive sign in expansions and a negative sign in recessions. This can be traded on TLT with Yahoo yield indices as the spread signal and an equity-drawdown proxy for the recession regime.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights for SPY, ^TNX and ^IRX must always be 0. Drop NaN yields and use the last available value on the decision date. Before 252 sessions of history exist, hold cash. Check that ^TNX and ^IRX are already in percent units; the spread is only compared with its own median.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review regime-yield-spread-bond-timing-andreasen-2020 --match yes` (or `--match no --note "..."`)
