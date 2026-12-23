# Tail-Risk Premium Proxy (SKEW Orthogonal to VIX) Timing of the S&P 500 (`skew-residual-tail-timing-andersen-2019`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: The Pricing of Tail Risk and the Equity Premium: Evidence From International Option Markets (Torben G. Andersen, Nicola Fusari, Viktor Todorov, 2019). https://doi.org/10.1080/07350015.2018.1564318
- Found by: openalex (`doi:10.1080/07350015.2018.1564318`); text used: open-access PDF (https://pure.au.dk/ws/files/120299496/rp18_02.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's own signal (a left-tail factor extracted from index option surfaces) needs option data we do not have. Its key finding, that the part of the tail factor not explained by volatility predicts equity returns, can be approximated with the free Yahoo indices ^SKEW and ^VIX, so I test that proxy at low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align ^SKEW, ^VIX and SPY on common sessions and drop NaNs before the regression. If fewer than 250 aligned observations are available, return weight 0. The 10-session mean of residuals uses residuals from the current regression fit, evaluated on the last 10 aligned days.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review skew-residual-tail-timing-andersen-2019 --match yes` (or `--match no --note "..."`)
