# 10-Day Moving Average Timing on the UK Market (EWU) (`ma10-uk-market-ewu-ahmad-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Assesing Performance of Moving Average Investment Timing Strategy Over the UK Stock Market (Muhammad Ishfaq Ahmad, Wang Guohui, Muhammad Yasir Rafiq, Mudassar Hasan, Ata-Ul-Haq Chohan, Anika Sattar, 2017). https://doi.org/10.1353/jda.2017.0077
- Found by: openalex (`doi:10.1353/jda.2017.0077#ma10-timing-on-country-etf-ewu`); text used: abstract only (no open full text)
- One of several strategies in this paper: MA10 timing on country ETF EWU: Hold EWU (iShares MSCI UK) when its close is above its 10-day SMA, otherwise cash, with daily rebalancing; a direct proxy of the UK market index timing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's UK market MA10 timing rule can be tested directly on the EWU country ETF with daily closes. It uses a different instrument from the main entry's volatility-quintile stock portfolios, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need at least 10 closes; before that, hold cash. Compare close strictly greater than the SMA (the window includes today's close).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma10-uk-market-ewu-ahmad-2017 --match yes` (or `--match no --note "..."`)
