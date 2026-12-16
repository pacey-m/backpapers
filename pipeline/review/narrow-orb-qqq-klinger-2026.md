# Narrow-Box Opening-Range Breakout on the Nasdaq 100 (QQQ) (`narrow-orb-qqq-klinger-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: Opening-Range Breakouts Across 29 Markets: Out-of-Sample Evidence and the Same-Bar Ambiguity Bias in Intraday Backtests (Walter Klinger, 2026). https://doi.org/10.5281/zenodo.25252521
- Found by: openalex (`doi:10.5281/zenodo.25252521`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a narrow-box opening-range breakout on the Nasdaq 100 with a stop-order entry. This can be approximated on QQQ with 5-minute bars. The details are filled in with standard choices and the confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the prior 20-session average daily range from the intraday bars (daily high minus low, regular hours only). If fewer than 20 prior sessions are available, stay flat. Track the per-day state (trade taken, ambiguous flag) in the function. Force flat at close-1 each day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review narrow-orb-qqq-klinger-2026 --match yes` (or `--match no --note "..."`)
