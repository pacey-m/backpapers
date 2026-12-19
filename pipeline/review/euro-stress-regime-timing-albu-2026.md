# European Stress Regime and Connectedness Timing (`euro-stress-regime-timing-albu-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: VOLATILITY REGIME SHIFTS AND STRESS TRANSMISSION IN EUROPEAN CAPITAL MARKETS: A DYNAMIC CONNECTEDNESS APPROACH (Lucian-Liviu Albu, Iulia Lupu, Radu Lupu, 2026). https://doi.org/10.55654/jfs.2026.11.21.02
- Found by: openalex (`doi:10.55654/jfs.2026.11.21.02`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives no explicit trading rule, but its volatility-regime and connectedness stress signal can be approximated from daily prices of European country ETFs and used as a risk-on/risk-off timing rule. The test is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use weekly decisions on the last session of each week. Percentile rank = fraction of the last 500 values of the rolling series that are <= the current value. Compute the rolling 63-day average pairwise correlation as a series over the history window. If fewer than 563 sessions are available for the correlation series, use whatever is available, subject to the 300-session minimum. Drop NaN columns and renormalize the weights if needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review euro-stress-regime-timing-albu-2026 --match yes` (or `--match no --note "..."`)
