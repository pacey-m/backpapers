# Implied Cost of Capital from the Ohlson-Juettner Model (`implied-cost-of-capital-gode-2003`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Inferring the Cost of Capital Using the Ohlson–Juettner Model (Dan Gode, Partha S. Mohanram, 2005). https://doi.org/10.1023/a:1027378728141
- Found by: openalex (`doi:10.1023/a:1027378728141`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper infers each firm's implied cost of capital from analyst earnings forecasts, which no free daily price series provides. The attached G-score (MS) label appears to belong to Mohanram's 2005 paper, and that signal also needs accounting data.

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
      `python -m pipeline review implied-cost-of-capital-gode-2003 --match yes` (or `--match no --note "..."`)
