# Winners-Minus-Losers Momentum Factor (German Six-Factor Paper) (`mom-factor-german-dirkx-2020`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: The Fama-French Five-Factor Model Plus Momentum: Evidence for the German Market (Philipp Dirkx, Franziska Julia Peter, 2020). https://doi.org/10.1007/s41464-020-00105-y
- Found by: openalex (`doi:10.1007/s41464-020-00105-y`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s41464-020-00105-y.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mostly factor-model regressions, but its momentum factor (winners minus losers, from the r2,12 signal) can be traded on daily prices. The other factors (value, profitability, investment) need accounting data and are not replicable.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use at most ~300 sessions of history. Skip stocks with insufficient history. If fewer than 50 stocks have a valid signal, hold cash. Weights are rescaled so long leg = +0.5 and short leg = -0.5.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mom-factor-german-dirkx-2020 --match yes` (or `--match no --note "..."`)
