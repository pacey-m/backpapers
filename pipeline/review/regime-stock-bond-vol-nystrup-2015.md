# Regime-Based Stock/Bond Allocation (volatility-regime proxy) (`regime-stock-bond-vol-nystrup-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Regime-Based Versus Static Asset Allocation: Letting the Data Speak (Peter Nystrup, Bo William Hansen, Henrik Madsen, Erik Lindström, 2015). https://doi.org/10.3905/jpm.2015.42.1.103
- Found by: openalex (`doi:10.3905/jpm.2015.42.1.103`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It describes regime-based allocation between a global stock index and a global government bond index. I implemented a simple volatility-regime proxy with persistence in place of the paper's time-varying-parameter hidden Markov model.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Require at least 520 sessions of history before producing weights; before that, hold 50/50. Use ACWI returns only for the regime signal. The hysteresis loop runs over the EWMA series from the point where the 500-session median benchmark can be computed, using the single final benchmark value for all thresholds.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review regime-stock-bond-vol-nystrup-2015 --match yes` (or `--match no --note "..."`)
