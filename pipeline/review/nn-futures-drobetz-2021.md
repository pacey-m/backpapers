# Neural-Network Long-Short Selection Across Futures Markets (`nn-futures-drobetz-2021`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Empirical asset pricing via machine learning: evidence from the European stock market (Wolfgang Drobetz, Tizian Otto, 2021). https://doi.org/10.1057/s41260-021-00237-x
- Found by: openalex (`doi:10.1057/s41260-021-00237-x#neural-network-futures-selection-from-price-signals`); text used: abstract only (open-access PDF: GET https://link.springer.com/content/pdf/10.1057/s41260-021-00237-x.pdf failed: HTTP Error 503: Backend is unhealthy)
- One of several strategies in this paper: Neural-network futures selection from price signals: Apply the same monthly price-characteristic neural network across a cross-section of futures (ES=F, NQ=F, RTY=F, YM=F, ZT=F, ZF=F, ZN=F, ZB=F, CL=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F, 6C=F, 6S=F). Go long the highest-forecast fifth and short the lowest-forecast fifth.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's neural-network forecasting idea can be applied to futures using only price characteristics, with a small network retrained inside the engine's price window. It trades a different asset class from the stock-based main entry, but it is a loose proxy built from the abstract only.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Month-ends inside the window are the last available session of each calendar month; the decision date t is itself a month-end. The first month in the window may be partial, but the 252-session history requirement excludes it.
- Daily returns are simple returns. Standard deviations use ddof=1.
- A market with zero or NaN 252-session volatility is ineligible at that date. A training observation also needs a valid close at the next month-end.
- Ranks: 2*(rank-1)/(n-1)-1, computed separately at each month-end over that date's eligible markets.
- Initialisation: np.random.RandomState(seed); weights normal with standard deviation sqrt(2/fan_in); biases zero.
- Adam: beta1=0.9, beta2=0.999, eps=1e-8. The gradient of the penalty is 0.002*W.
- Break forecast ties by the order of the instruments list (stable sort).
- If n < 5, return all zero weights.
- Return a full weight vector at every month-end, with zeros for unselected markets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review nn-futures-drobetz-2021 --match yes` (or `--match no --note "..."`)
