# GARCH Volatility Timing on Bond, Commodity and Currency Futures (`garch-voltiming-futures-shen-2019`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Volatility Timing in CPF Investment Funds in Singapore: Do They Outperform Non-CPF Funds? (Xiaoyi Shen, Albert K. C. Tsui, Zhaoyong Zhang, 2019). https://doi.org/10.3390/risks7040106
- Found by: openalex (`doi:10.3390/risks7040106#garch-volatility-timing-on-non-equity-futures`); text used: open-access PDF (https://www.mdpi.com/2227-9091/7/4/106/pdf?version=1571981457), read in memory, references and proofs removed (6,602 characters)
- One of several strategies in this paper: GARCH volatility timing on non-equity futures: Apply the same rule (long only while the GARCH volatility forecast is at or below its 500-session mean, otherwise flat) with equal risk-free sleeves to ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, 6E=F, 6J=F and 6A=F. Daily decisions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's GARCH volatility-timing signal needs only daily prices, so it can be applied to the requested bond, energy, metal, grain and currency futures. These markets are distinct from equity timing, although the rule is our own derivation from a fund-performance study.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return the full target weight vector at every daily decision; there is no 'no change' state.

The 550-return minimum and the 500-forecast mean apply to each market on its own non-missing returns.

The grid recursion can be vectorised over all valid (alpha, beta) pairs with numpy: one loop over time, with an array of h across pairs. Store the h path so the best pair's forecasts do not need recomputing.

The forecast series is h(2) to h(n+1), where n is the number of residuals. Take the last 500 of these square roots. The likelihood uses h(1) to h(n).

If V is zero or not finite, set the weight to 0.

Use simple returns, not log returns. Rely only on returns and never on price levels, because the prices are back-adjusted.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review garch-voltiming-futures-shen-2019 --match yes` (or `--match no --note "..."`)
