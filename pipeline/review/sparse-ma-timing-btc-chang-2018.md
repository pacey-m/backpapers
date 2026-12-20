# Sparse 7-Day-Sampled 200-Day Moving Average Timing on Bitcoin (`sparse-ma-timing-btc-chang-2018`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Long Run Returns Predictability and Volatility with Moving Averages (Chia‐Lin Chang, Jukka Ilomäki, Hannu Laurila, Michael J. McAleer, 2018). https://doi.org/10.3390/risks6040105
- Found by: openalex (`doi:10.3390/risks6040105#sparse-ma-timing-on-btc`); text used: open-access PDF (https://www.mdpi.com/2227-9091/6/4/105/pdf?version=1537609933), read in memory
- One of several strategies in this paper: Sparse MA timing on BTC: Apply a shorter sparse MA rule to BTC-USD: the average of closes every 7 days over the past 200 days. Long when the close is above it, otherwise cash, decided daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's sparse moving-average timing rule needs only daily closes, so it can be applied to BTC-USD as a distinct crypto version. It is long-or-cash and out of the market a substantial part of the time.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use close[-1 - 7*k] for k=0..28 (29 values) and average them. Compare close[-1] to that average. Weight 1 if above, else 0. Return 0 weight if fewer than 197 closes are available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sparse-ma-timing-btc-chang-2018 --match yes` (or `--match no --note "..."`)
