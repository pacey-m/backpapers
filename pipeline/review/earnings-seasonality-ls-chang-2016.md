# Earnings Seasonality Long-Short (`earnings-seasonality-ls-chang-2016`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Being Surprised by the Unsurprising: Earnings Seasonality and Stock Returns (Tom Chang, Samuel M. Hartzmark, David H. Solomon, Eugene F. Soltes, 2016). https://doi.org/10.1093/rfs/hhw044
- Found by: openalex (`doi:10.1093/rfs/hhw044`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal ranks each firm's quarters by historical earnings (EPS) relative to its other quarters, which needs accounting and earnings-announcement data that daily prices cannot supply. A price-only proxy would just be a same-month return seasonality strategy, which the library already has.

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
      `python -m pipeline review earnings-seasonality-ls-chang-2016 --match yes` (or `--match no --note "..."`)
