# Short-Duration RLBO Post-IPO Underperformance (`rlbo-short-duration-underperf-cao-2011`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: IPO Timing, Buyout Sponsors’ Exit Strategies, and Firm Performance of RLBOs (Jerry Cao, 2011). https://doi.org/10.1017/s0022109011000160
- Found by: openalex (`doi:10.1017/s0022109011000160`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an empirical study of reverse-LBO IPOs. Its signal is the buyout duration of each RLBO and hot-IPO-market conditions, and it relates these to post-IPO operating performance and bankruptcy. That needs IPO, deal and accounting data, not daily prices, so no free price series can stand in for it.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rlbo-short-duration-underperf-cao-2011 --match yes` (or `--match no --note "..."`)
