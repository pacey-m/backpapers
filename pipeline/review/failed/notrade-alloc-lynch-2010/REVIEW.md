# Predictability-Timed Two-Asset Allocation with a No-Trade Band (`notrade-alloc-lynch-2010`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: Multiple Risky Assets, Transaction Costs, and Return Predictability: Allocation Rules and Implications for U.S. Investors (Anthony W. Lynch, Sinan Tan, 2010). https://doi.org/10.1017/s0022109010000360
- Found by: openalex (`doi:10.1017/s0022109010000360`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes an allocation rule over two risky assets with predictable returns and proportional costs (state-dependent targets with a no-trade region), which can be approximated with two equity ETFs and a dividend-yield predictor built from free index data. All the specifics are our own assumptions because only the abstract is available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep the last-set weights as state in the strategy (start at 0, 0). If the engine interface exposes current weights and requires statelessness, use those instead. Return 'no change' when both are inside the band. Build month-end series by grouping by calendar month and taking the last non-missing value; ^IRX may have gaps, so forward-fill it. x(m) needs month-end m-12, so the first usable x is the 13th month-end in the window. The first month in the window may be partial, which is harmless because only its last close is used. The regression pair (x(m), r(m+1)) must have m+1 no later than the current month-end. If Sigma is singular or any input is missing, make no change. A target of 0 because there are too few pairs means both weights are set to 0 directly, without the band.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review notrade-alloc-lynch-2010 --match yes` (or `--match no --note "..."`)
