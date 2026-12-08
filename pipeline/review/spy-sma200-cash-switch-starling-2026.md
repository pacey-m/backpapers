# SPY 200-Day Moving Average Cash Switch (`spy-sma200-cash-switch-starling-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Six-Factor Residual Attribution, Purged Walk-Forward Validation & Volatility-Parity Risk Governance (Starling Quantitative Research, 2026). https://doi.org/10.5281/zenodo.24222815
- Found by: openalex (`doi:10.5281/zenodo.24222815#sma-200-binary-cash-switch`); text used: abstract only (no open full text)
- One of several strategies in this paper: SMA-200 binary cash switch: Hold SPY while its close is above its 200-day simple moving average and move fully to cash otherwise, checked daily. The paper uses this rule as a whipsaw-prone comparison for its portable-alpha core.
- Model: claude-opus-5-5
- Decision: replicate. The SMA-200 binary cash switch on SPY needs only daily SPY closes and fits the engine directly. Its signal is a price trend filter, unrelated to the main entry's alternative-data catalyst signals. The details come from the abstract and the standard form of the rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Require at least 200 closes before the first signal; before that, hold no position. On the first valid decision, set the weight from the signal (1.0 or 0) directly. After that, emit a new target only on a state change, or simply always return the target weight, which gives the same result. Use adjusted closes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review spy-sma200-cash-switch-starling-2026 --match yes` (or `--match no --note "..."`)
