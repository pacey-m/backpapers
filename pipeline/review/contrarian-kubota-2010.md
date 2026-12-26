# One-Year Contrarian Long-Short in Individual Stocks (`contrarian-kubota-2010`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Expected Return, Liquidity Risk, and Contrarian Strategy: Evidence from the Tokyo Stock Exchange (Keiichi Kubota, Hitoshi Takehara, 2010). https://doi.org/10.1108/03074351011056518
- Found by: openalex (`doi:10.1108/03074351011056518`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract reports that past one-year returns help predict abnormal returns, and the title frames this as a contrarian strategy, which can be tested with daily stock prices. The size, turnover and book-to-market signals need data the engine does not have, and the Tokyo market has to be replaced by S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes from the daily price window (last available session of each calendar month, including the decision date) and compare the latest with the one 12 rows earlier. Do not forward-fill across missing month-end prices; exclude those stocks. If fewer than 13 month-ends are available or n is 0, return all-zero weights. Break ties deterministically (for example by ticker with a stable sort). Restrict to the columns that are members on the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review contrarian-kubota-2010 --match yes` (or `--match no --note "..."`)
