# NY Open Opening-Range Bias + Inversion FVG Retest (QQQ) (`ny-open-ifvg-qqq-syed-2026`)

- Outcome: **published** on 2026-12-14 (AI-generated, unverified)
- Paper: NY Open iFVG → POC Magnet v2: Opening-Range Bias, Displacement-Inverted Fair Value Gaps and Session Volume-Profile Targets - Signal Rules, Mathematics and Trade-by-Trade Validation on NAS100 (Abdul Rasheed Syed, 2026). https://doi.org/10.5281/zenodo.25107816
- Found by: openalex (`doi:10.5281/zenodo.25107816`); text used: open-access PDF (https://zenodo.org/records/25107817/files/Syed_NYOpen_iFVG_POC_Magnet_v2_Research_Paper.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The core rules (opening-range bias, swing structure, displacement-inverted FVG retest, R-based stop and targets) can be computed from intraday OHLC bars of a US-listed ETF. QQQ stands in for NAS100, and the volume-profile POC targets are dropped because the paper shows they rarely matter.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build 15-minute bars from 1-minute data aligned at 09:30 (bars 09:30, 09:45, ..., 15:45). A bar's decision time is its close (e.g. the 09:30 bar is decided at 09:45). The OR state only starts being evaluated after the 09:30 bar completes. Reset the daily trade count, OR state and cooldown each day, but keep pivots, tau, the ATR and the FVG list across days (drop FVGs older than 150 bars). Ignore bars with zero range when computing FVGs only if they cause errors. Stop widening: if R < 0.35*ATR, set Stop = entry -/+ 0.35*ATR. After TP1, the remaining position is half of the original weight. Do not enter after the 11:45 bar close, and flatten at 'close-1' every day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ny-open-ifvg-qqq-syed-2026 --match yes` (or `--match no --note "..."`)
