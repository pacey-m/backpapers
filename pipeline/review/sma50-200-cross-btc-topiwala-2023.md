# SMA 50/200 Crossover Timing on Bitcoin (`sma50-200-cross-btc-topiwala-2023`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Surviving Black Swans II: Timing the 2020–2022 Roller Coaster (Pankaj Topiwala, 2023). https://doi.org/10.3390/jrfm16020106
- Found by: openalex (`doi:10.3390/jrfm16020106#sma50-200-crossover-on-btc`); text used: open-access PDF (https://www.mdpi.com/1911-8074/16/2/106/pdf?version=1675939515), read in memory
- One of several strategies in this paper: SMA50/200 crossover on BTC: Daily rule on BTC-USD: long when SMA50 > SMA200, flat otherwise.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's basic Algorithm 1 (SMA50/200 crossover) can be applied to BTC-USD with daily closes. It is a distinct asset class from the main entry, and the id is new.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the simple moving average of closes including the current day. Return weight 1.0 or 0.0 for BTC-USD. Before 200 closes exist, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sma50-200-cross-btc-topiwala-2023 --match yes` (or `--match no --note "..."`)
