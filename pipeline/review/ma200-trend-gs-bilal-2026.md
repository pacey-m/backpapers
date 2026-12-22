# 200-Day Moving-Average Trend Rule on Goldman Sachs (`ma200-trend-gs-bilal-2026`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Risk, Return and Volatility Regimes in Goldman Sachs Stock, 1999–2026: A Visual Exploratory Analysis (Sareena Bilal, 2026). https://doi.org/10.6084/m9.figshare.35443747
- Found by: openalex (`doi:10.6084/m9.figshare.35443747`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a simple 200-day moving-average trend rule on Goldman Sachs stock. It can be implemented directly from daily adjusted closes, with the unstated details filled in.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Single instrument GS. Weight 1.0 if close > SMA200 (needs 200 closes), else 0. Use the previous-day weight only if the engine requires one; there is no state beyond the signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma200-trend-gs-bilal-2026 --match yes` (or `--match no --note "..."`)
