# Upbit 8am-rise / 9am-fall hour-of-day effect on BTC and ETH (`kst-hour-effect-btc-eth-lee-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: 업비트 원화마켓 가상자산의 시간대 효과: 오전 8시 상승과 9시 하락, 그리고 "새벽 급등 후 9시 붕괴" 가설의 검증 (보완판) (Moogeon Lee, 2026). https://doi.org/10.5281/zenodo.25547291
- Found by: openalex (`doi:10.5281/zenodo.25547291`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a time-of-day pattern in Korean crypto returns: a rise at 8 a.m. KST, then falls at 9 and 10 a.m. KST. This can be tested with intraday UTC-timed positions in BTC and ETH on Coinbase 1-minute data, though only as a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision times are UTC strings: '23:00', 'close', '02:00'. Weights are fixed by clock time only. At the 'close' decision, go straight from +0.5 each to -0.5 each. Return all-zero weights at any other time or if data is missing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review kst-hour-effect-btc-eth-lee-2026 --match yes` (or `--match no --note "..."`)
