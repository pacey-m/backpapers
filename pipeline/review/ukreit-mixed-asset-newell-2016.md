# UK REITs in a Mean-Variance Mixed-Asset Portfolio (`ukreit-mixed-asset-newell-2016`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The significance and performance of UK-REITs in a mixed-asset portfolio (Graeme R. Newell, Muhammad Jufri Marzuki, 2016). https://doi.org/10.1108/jerer-08-2015-0032
- Found by: openalex (`doi:10.1108/jerer-08-2015-0032`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper assesses UK-REITs in a UK mixed-asset portfolio with efficient frontiers, which can be tested as a rolling mean-variance allocation using free daily prices of UK equity, REIT and gilt ETFs. It is an allocation scheme built from the abstract only, so confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use a deterministic grid over integer percentages (i, j, 100-i-j). On ties, keep the first in grid order. Skip portfolios with zero variance. Drop NaNs by forward-filling before taking month-end closes, since London and NYSE holidays differ. Yahoo London series sometimes have pence/pound unit glitches (jumps of about 100x); if a daily price ratio is near 100 or 0.01, rescale it before computing returns. Only ratios of prices are used, so the quote units (GBp or GBP) do not otherwise matter.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ukreit-mixed-asset-newell-2016 --match yes` (or `--match no --note "..."`)
