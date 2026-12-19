# Price-Based Anomaly Composite Long-Short (q-factor anomaly set) (`price-anomaly-digest-hou-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Digesting Anomalies: An Investment Approach (Kewei Hou, Chen Xue, Lu Zhang, 2015). https://doi.org/10.1093/rfs/hhu068
- Found by: openalex (`doi:10.1093/rfs/hhu068`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/rfs/article-pdf/28/3/650/24450149/hhu068.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The q-factor model needs accounting data (investment, ROE), but the paper's anomaly set includes price-only anomalies (momentum, short-term reversal, volatility, 52-week high). I test a composite long-short of those on point-in-time S&P 500 members, implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rank with pandas percentile ranks (pct=True). The first decision needs 252 sessions of history. Drop NaN stocks per signal before averaging, or require all four signals present. If fewer than 50 stocks are valid, hold no change.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review price-anomaly-digest-hou-2015 --match yes` (or `--match no --note "..."`)
