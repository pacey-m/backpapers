# Cluster-Divergence Risk Budgeting across Asset-Class Futures (`klrp-futures-carbone-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Entropy-informed risk parity and structural risk allocation (A. Carbone, Linda Ponta, Luigi Riso, Maria Grazia Zoia, 2026). https://doi.org/10.1016/j.irfa.2026.105551
- Found by: openalex (`doi:10.1016/j.irfa.2026.105551#entropy-informed-risk-parity-across-asset-class-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Entropy-informed risk parity across asset-class futures: The same monthly risk-budgeting rule, with budgets inversely proportional to the Kullback-Leibler cluster divergence of daily volatility, applied long-only to futures on different asset classes: ES=F, ZN=F, GC=F, CL=F, ZC=F and 6E=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule needs only daily returns of six liquid futures, so it can be tested with the engine, although the volatility-cluster measure must be specified by us because only the abstract is available. It applies the idea to a cross-asset universe instead of equity indices, so its returns should differ from the main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use returns only, never price levels (futures are back-adjusted). Drop non-finite returns before aligning the six markets. Drop the undefined leading values of v and m before marking above or below, so warm-up NaNs never create crossings. A duration is the index difference between successive crossing dates, so its minimum is 1. If some window n yields fewer than two crossings for a market, skip that n in the average. If no window is usable for any market, use equal budgets for all six. For the solver, start at w_i = 1/sqrt(S_ii). Update each i with w_i = (-c_i + sqrt(c_i^2 + 4*S_ii*b_i)) / (2*S_ii), where c_i = sum over j != i of S_ij*w_j. Iterate until the largest change is below 1e-10 or 1000 sweeps have run, then normalise.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review klrp-futures-carbone-2026 --match yes` (or `--match no --note "..."`)
