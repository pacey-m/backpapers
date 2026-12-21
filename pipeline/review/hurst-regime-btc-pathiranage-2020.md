# Bitcoin Hurst-Exponent Persistence Switch (`hurst-regime-btc-pathiranage-2020`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: The inefficiencies of bitcoins in developing countries (Heshan Sameera Kankanam Pathiranage, Huilin Xiao, Weifeng Li, 2020). https://doi.org/10.1080/13504851.2020.1757610
- Found by: openalex (`doi:10.1080/13504851.2020.1757610`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract shows that Bitcoin returns are inefficient: R/S Hurst, runs and autocorrelation tests reject a random walk. I turned that into a tradable rule that follows or fades short-term Bitcoin moves depending on a rolling Hurst exponent. This is an abstract-only implementation, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only the last 256 returns. If fewer than 2 valid block sizes remain, stay flat. Rebalance daily and only trade when the target weight changes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hurst-regime-btc-pathiranage-2020 --match yes` (or `--match no --note "..."`)
