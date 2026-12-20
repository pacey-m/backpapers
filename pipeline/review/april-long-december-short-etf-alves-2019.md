# Long April, Short December Diversified ETF Basket (`april-long-december-short-etf-alves-2019`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Exposition of evidence for idiosyncratic versus induced seasonality in ETF performance (Carlos Francisco Ferreira Alves, Duarte André de Castro Reis, 2019). https://doi.org/10.1080/13504851.2019.1606397
- Found by: openalex (`doi:10.1080/13504851.2019.1606397#april-long-december-short-etf-basket`); text used: abstract only (no open full text)
- One of several strategies in this paper: April-long December-short ETF basket: Monthly rebalance: long an equal-weight diversified ETF basket during April and short it during December, flat in other months.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes April outperformance and December underperformance across ETFs, which can be traded as a calendar rule on a diversified ETF basket using daily closes. Details are filled with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decisions: on the last session of March go long, on the last session of November go short, on the last session of April and December go flat; other months keep 0. The basket mixes all asset classes; if an ETF lacks data on a date, renormalise equal weights across available ones.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review april-long-december-short-etf-alves-2019 --match yes` (or `--match no --note "..."`)
