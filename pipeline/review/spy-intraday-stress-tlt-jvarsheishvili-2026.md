# SPY Intraday Volatility-Stress Trigger, Long Treasuries (`spy-intraday-stress-tlt-jvarsheishvili-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Is SPY an Intraday Tripwire? Detecting Volatility Regime Shifts and Testing Their Cross-Market Reach (Akaki Jvarsheishvili, Cagla Yildirim, 2026). https://doi.org/10.5281/zenodo.24512826
- Found by: openalex (`doi:10.5281/zenodo.24512826`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives no trading rule, but its intraday volatility-regime-switch signal on SPY and its cross-market test (Treasuries after a switch) can be turned into a testable rule with 5-minute bars. This is implemented from the abstract only, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 5-minute SPY bars; compute log returns within the day only (first bar return from open to its close). The SPY weight must always be 0. If the day's data is incomplete (early close), skip and stay flat. Baseline is the median of past daily RV_open-to-15:30 values, excluding today.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review spy-intraday-stress-tlt-jvarsheishvili-2026 --match yes` (or `--match no --note "..."`)
