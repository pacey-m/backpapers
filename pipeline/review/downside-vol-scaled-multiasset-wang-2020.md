# Downside-Volatility-Scaled Multi-Asset ETF Portfolio (`downside-vol-scaled-multiasset-wang-2020`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Should Mutual Fund Investors Time Volatility? (Feifei Wang, Xuemin Sterling Yan, Lingling Zheng, 2020). https://doi.org/10.1080/0015198x.2020.1822705
- Found by: openalex (`doi:10.1080/0015198x.2020.1822705`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper studies mutual funds, which are not in the data, but its core rule (scale exposure inversely to recent downside volatility) can be tested on liquid multi-asset ETFs as a proxy for the funds. Because only the abstract is available, this is a low-confidence implementation.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
If DV is zero or NaN for an ETF, give it weight 0. Need at least 64 sessions of history before the first decision. Weights are all non-negative and total at most 1.5.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review downside-vol-scaled-multiasset-wang-2020 --match yes` (or `--match no --note "..."`)
