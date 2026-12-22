# Market-State-Gated Long-Short Momentum (`state-gated-momentum-ls-hanauer-2014`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Is Japan Different? Evidence on Momentum and Market Dynamics (Matthias Xaver Hanauer, 2014). https://doi.org/10.1111/irfi.12024
- Found by: openalex (`doi:10.1111/irfi.12024`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It says momentum pays off when the market stays in one state and fails when the state flips. I turn that into a tradable, state-gated long-short momentum rule on S&P 500 stocks, since Japanese stocks are not available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decisions. Drop stocks with missing prices in the 252-session window. Lookback needs 252+63 = 315 sessions of SPY history; otherwise stay flat. If fewer than 50 valid stocks, stay flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review state-gated-momentum-ls-hanauer-2014 --match yes` (or `--match no --note "..."`)
