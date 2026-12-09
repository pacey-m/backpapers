# Liquidity Sweep, FVG Inversion and Trendline Break on 15-Minute QQQ (`sweep-ifvg-trendline-qqq-syed-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: Sweep → IFVG → Trendline Break: A Refined Three-Confirmation Intraday Strategy - Definition and Multi-Timeframe Evaluation on NAS100 (Abdul Rasheed Syed, 2026). https://doi.org/10.5281/zenodo.24442588
- Found by: openalex (`doi:10.5281/zenodo.24442588`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The rule is a mechanical intraday price-pattern sequence: a liquidity sweep, then a fair value gap inversion, then a trendline break, with a fixed stop and a 2R target. It can be approximated on 15-minute QQQ bars during regular hours. The London killzone, the Asia/London session levels and the CFD itself are unavailable, so this is a loose proxy built from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the 15-minute bars from 09:30 ET; the first bar closes at 09:45. Bar indices for the trendline run over the concatenated previous and current session bars, ignoring the overnight gap in time. A swing point near the end of the window is not confirmed until 2 later bars exist, so do not use unconfirmed swings. Track the state (pending sweep, inversion bar, stop) per side and reset it each day. If the previous session is missing (the first day of data), use only today's swing points. The exit check at 'close-1' happens regardless of stop or target. A stop touched on the entry bar itself is ignored: start checking exits from the next completed bar.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sweep-ifvg-trendline-qqq-syed-2026 --match yes` (or `--match no --note "..."`)
