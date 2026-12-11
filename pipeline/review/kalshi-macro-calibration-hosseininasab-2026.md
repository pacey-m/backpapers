# Calibration-Bias Correction in Kalshi Macro Prediction Markets (`kalshi-macro-calibration-hosseininasab-2026`)

- Outcome: **not_replicable** on 2026-12-11 (AI-generated, unverified)
- Paper: Calibration Bias in Kalshi Macroeconomic Prediction Markets: A Cross-Market Study of Non-Persistence (Seyedeh Fatemeh Hosseininasab, M.J. Shayegan, 2026). https://doi.org/10.2139/ssrn.7771381
- Found by: ssrn (`doi:10.2139/ssrn.7771381`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper tests a correction rule that bets on contracts whose historical price buckets were mispriced, which is a tradable idea. Its signal and instruments are Kalshi macro event contracts, and no free daily price series supplies their prices or outcomes.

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
      `python -m pipeline review kalshi-macro-calibration-hosseininasab-2026 --match yes` (or `--match no --note "..."`)
