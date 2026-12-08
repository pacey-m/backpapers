# Random-Walk Yield-Slope Timing of Treasuries (`rw-slope-bond-timing-choi-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: A Tale of Two Agents: Rethinking the Benchmark for Bond Return Predictability (Hoyong Choi, 2026). https://doi.org/10.2139/ssrn.7682408
- Found by: ssrn (`doi:10.2139/ssrn.7682408`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The core signal is a yield-curve slope that, if yields follow a random walk, equals the expected excess return on a Treasury bond. It can be built from Yahoo Treasury yield tickers and traded through a Treasury ETF with a variance-scaled, constrained mean-variance weight. Only the abstract is available, so every detail is our assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The Yahoo yield tickers quote percent (e.g. 4.25 means 4.25%), so divide by 100. Forward-fill missing yield values before using them. At the first decision, fewer than 63 IEF returns may exist: use what is available if there are at least 20 returns, otherwise return zero weights. If V is zero or NaN, hold 0. Weights for ^IRX, ^FVX and ^TNX must always be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rw-slope-bond-timing-choi-2026 --match yes` (or `--match no --note "..."`)
