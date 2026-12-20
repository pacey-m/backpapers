# Conditional Volatility Targeting on the S&P 500 (`conditional-voltarget-spy-bongaerts-2020`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Conditional Volatility Targeting (Dion Bongaerts, Xiaowei Kang, Mathijs A. van Dijk, 2020). https://doi.org/10.1080/0015198x.2020.1790853
- Found by: openalex (`doi:10.1080/0015198x.2020.1790853`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/0015198X.2020.1790853?needAccess=true)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a rule that changes equity exposure only when realized volatility is extreme, and daily SPY prices are enough to test it. Details are filled with standard choices and the confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only the SPY close history passed in. Compute the rolling 126-day std of daily returns across the window. If fewer than about 300 vol observations are available, return weight 1. Percentile rank = fraction of the series <= latest value.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review conditional-voltarget-spy-bongaerts-2020 --match yes` (or `--match no --note "..."`)
