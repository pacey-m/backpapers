# Business-Cycle Black-Litterman Global Tactical Allocation (`cycle-bl-gtaa-mikaelian-2013`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Cycle-Adjusted Capital market expectations under Black-Litterman framework in Global tactical asset allocation (Anna Mikaelian, 2013). https://cyberleninka.ru/article/n/cycle-adjusted-capital-market-expectations-under-black-litterman-framework-in-global-tactical-asset-allocation/pdf
- Found by: openalex (`title:cycle adjusted capital market expectations under black litterman framework in global tactical asset allocation`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is a tradable tactical allocation that tilts a Black-Litterman portfolio by business-cycle phase. Its macro-indicator phase forecast can only be approximated, here with the yield curve, the short rate and the equity trend from Yahoo prices, so this is a loose, low-confidence test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
^TNX and ^IRX are yields quoted in percent, so S and dr are in percentage points; forward-fill their missing days before taking month-end values. ^IRX can be near zero or slightly negative, which needs no special handling. Compute returns only on rows where all six ETFs have prices. Solve the constrained optimisation deterministically with numpy, for example by projected gradient ascent onto the simplex: start at w_eq, use step 1/(delta * largest eigenvalue of Sigma), and run until the change is below 1e-10 or for at most 20000 iterations. With Omega = diag(tau*Sigma), use np.linalg.solve rather than an explicit inverse. Set weights below 1e-6 to zero and renormalise.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review cycle-bl-gtaa-mikaelian-2013 --match yes` (or `--match no --note "..."`)
