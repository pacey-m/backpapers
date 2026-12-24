# Hurst-Gated Trend Following on Emerging-Market ETFs (`hurst-persistence-em-etf-trend-caporale-2022`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Persistence in ESG and conventional stock market indices (Guglielmo Maria Caporale, Luis A. Gil‐Alana, Alex Plastun, Інна Макаренко, 2022). https://doi.org/10.1007/s12197-022-09580-0
- Found by: openalex (`doi:10.1007/s12197-022-09580-0`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s12197-022-09580-0.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper only measures persistence (Hurst exponent, fractional integration) and says that persistent emerging markets offer room for trading strategies, without defining one. I derived a testable rule: follow the trend only where a rolling R/S Hurst exponent shows persistence. Confidence is low because this is our own construction.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log returns of adjusted closes. With a 250-return window and block sizes 10/25/50/125, the number of blocks is 25/10/5/2. Trim the oldest returns so the blocks fit exactly. Require at least 251 closes before trading. Weights for non-qualifying ETFs are 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hurst-persistence-em-etf-trend-caporale-2022 --match yes` (or `--match no --note "..."`)
