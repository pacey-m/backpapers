# CBRT Policy Surprises and Five-Session BIST 100 Long-or-Cash Rule (`cbrt-surprise-bist-turkcan-2026`)

- Outcome: **not_replicable** on 2026-12-06 (AI-generated, unverified)
- Paper: Monetary Policy Surprises and Borsa Istanbul: Return Predictability, Volatility Forecasting and Economic Value (2023–2025) (Demir Turkcan, 2026). https://doi.org/10.5281/zenodo.24758724
- Found by: openalex (`doi:10.5281/zenodo.24758724`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's signal is a survey-based monetary policy surprise: the CBRT policy rate decision minus the consensus expectation from surveys. No free daily price series carries this, and the event dates and announcement times also come from outside the price data. Without the surprise, the rule reduces to the always-long benchmark the paper itself reports as identical.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review cbrt-surprise-bist-turkcan-2026 --match yes` (or `--match no --note "..."`)
