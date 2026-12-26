# Temperature Sensitivity and Stock Mispricing (`temperature-sensitivity-cuculiza-2025`)

- Outcome: **not_replicable** on 2026-12-26 (AI-generated, unverified)
- Paper: Temperature Sensitivity, Mispricing, and Predictable Returns (Carina Cuculiza, Alok Kumar, Wei Xin, Chendi Zhang, 2025). https://doi.org/10.1287/mnsc.2023.00972
- Found by: openalex (`doi:10.1287/mnsc.2023.00972`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is each firm's sensitivity to temperature changes, which needs historical temperature records linked to firm locations. The engine only has price data, and no price series is a credible stand-in for local temperature.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review temperature-sensitivity-cuculiza-2025 --match yes` (or `--match no --note "..."`)
