# Crash Sensitivity Premium: Long High Lower-Tail-Dependence Stocks, Short Low (`crash-sensitivity-chabiyo-2018`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Crash Sensitivity and the Cross Section of Expected Stock Returns (Fousseni Chabi-Yo, Stefan Ruenzi, Florian Weigert, 2018). https://doi.org/10.1017/s0022109018000121
- Found by: openalex (`doi:10.1017/s0022109018000121`); text used: open-access PDF (http://ux-tauri.unisg.ch/RePEc/usg/sfwpfi/WPF-1324.pdf), read in memory, references and proofs removed (16,852 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Lower tail dependence needs only daily returns of each stock and the market, so the long-short sort can be run on point-in-time S&P 500 members. The paper's choice among 64 copula mixtures is replaced by one fixed mixture that the paper also tests.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.048, annual vol: None
- Where: Conclusion (Section 4) of the February 2016 working paper: equal-weighted strong-minus-weak LTD quintile spread of 4.8% a year, 1963-2012, all US common stocks, with the full 64-copula selection. The value-weighted spread (Table 4, Panel A) is 0.360% a month, or 4.32% a year.

## Notes from extraction to coding
SP500 columns change over time; SPY is the extra column and must be excluded from ranking even though it is in the data (give it weight 0).

Compute returns without forward-filling missing prices.

No scipy: get the normal quantile with an Acklam-style rational approximation, or by bisection on math.erf.

Speed: u and v lie on the grid rank/(n+1), so for each n you can precompute n-by-n density tables for every grid value and index into them (cache by n). With tied average ranks, evaluate the densities directly, or round the rank to the nearest integer before the lookup; either is acceptable. Vectorise across stocks.

Numerics: compute the Clayton density in logs and then exponentiate. Floor the mixture density at 1e-300 before taking logs.

EM update: resp_j = w_j*c_j / sum(w*c), then w_j = mean(resp_j).

In grid maximisation, take the first (smallest) grid value on ties.

If fewer than 50 stocks are eligible, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crash-sensitivity-chabiyo-2018 --match yes` (or `--match no --note "..."`)
