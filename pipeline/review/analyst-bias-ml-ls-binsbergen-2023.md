# Short Firms with Upward-Biased Analyst Earnings Forecasts (ML Benchmark) (`analyst-bias-ml-ls-binsbergen-2023`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: Man versus Machine Learning: The Term Structure of Earnings Expectations and Conditional Biases (Jules H. van Binsbergen, Xiao Han, Alejandro Lopez-Lira, 2023). https://doi.org/10.1093/rfs/hhac085
- Found by: openalex (`doi:10.1093/rfs/hhac085`); text used: full text (https://openaccess.city.ac.uk/id/eprint/28039/16/hhac085.pdf), read in memory, references and proofs removed (6,205 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper has a clear monthly long-short stock strategy, but its signal is the gap between I/B/E/S analyst earnings forecasts and a random-forest forecast built partly on accounting ratios. Daily prices contain neither, and any price-only substitute would be a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: No Sharpe ratio, annual return or volatility is reported. Table 5, Panel A (Average BE, value-weighted quintiles, 1986-2019) gives a monthly highest-minus-lowest return of -1.46% (t = -5.11), which is a gain of 1.46% a month for the long-low, short-high trade.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review analyst-bias-ml-ls-binsbergen-2023 --match yes` (or `--match no --note "..."`)
