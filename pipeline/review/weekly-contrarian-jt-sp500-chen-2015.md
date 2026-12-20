# Weekly Contrarian Winner-Minus-Loser Strategy (S&P 500) (`weekly-contrarian-jt-sp500-chen-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Contrarian strategy and herding behaviour in the Chinese stock market (Qiwei Chen, Xiuping Hua, Ying Jiang, 2015). https://doi.org/10.1080/1351847x.2015.1071715
- Found by: openalex (`doi:10.1080/1351847x.2015.1071715`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a weekly Jegadeesh-Titman style contrarian strategy (long past losers, short past winners), which can be tested with daily prices of S&P 500 members. The Chinese market is not available, so the S&P 500 is the substitute.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On each weekly date, compute the 20-session return per stock, drop NaNs, and take n = max(1, floor(0.1 * N)) stocks for each leg. Long weights are +0.5/n each and short weights are -0.5/n each. Return an empty portfolio if fewer than 30 stocks are valid.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekly-contrarian-jt-sp500-chen-2015 --match yes` (or `--match no --note "..."`)
