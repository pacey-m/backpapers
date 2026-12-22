# 50/200-Day SMA Crossover Timing on the Nasdaq (long/short) (`sma50-200-cross-nasdaq-topiwala-2023`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Surviving Black Swans II: Timing the 2020–2022 Roller Coaster (Pankaj Topiwala, 2023). https://doi.org/10.3390/jrfm16020106
- Found by: openalex (`doi:10.3390/jrfm16020106`); text used: open-access PDF (https://www.mdpi.com/1911-8074/16/2/106/pdf?version=1675939515), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core rule is a 50/200-day simple moving-average crossover that decides each day whether to be long, out or short a Nasdaq index. This can be run directly on daily closes of an ETF proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use QQQ only. Weight = +1 if SMA50 > SMA200 else -1; no position until 200 observations are available. Daily rebalance. History is limited to about 700 sessions, which is enough for the 200-day average.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sma50-200-cross-nasdaq-topiwala-2023 --match yes` (or `--match no --note "..."`)
