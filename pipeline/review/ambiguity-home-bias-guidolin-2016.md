# Ambiguity-Averse International Allocation with a CAPM Prior (`ambiguity-home-bias-guidolin-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Ambiguity Aversion and Underdiversification (Massimo Guidolin, Hening Liu, 2016). https://doi.org/10.1017/s0022109016000466
- Found by: openalex (`doi:10.1017/s0022109016000466`); text used: abstract only (open-access PDF unreadable or too short)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper studies how a US investor should split money between domestic and foreign equities, which can be tested with country ETFs and a T-bill rate signal. Only the abstract is available, so the model is a simplified, assumption-heavy version.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes are the last available close in each calendar month up to the decision date. ^IRX is quoted in percent; forward-fill it if missing and floor nothing. Returns use the 31 most recent month-ends. If fewer than 31 month-ends with complete data for all seven ETFs exist, return zero weights (or no position). Use np.linalg.solve for inverse(S)*a, and fall back to np.linalg.pinv if S is singular. The SPY weight formula uses the unscaled w_f; apply the gross-exposure scaling only afterwards.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ambiguity-home-bias-guidolin-2016 --match yes` (or `--match no --note "..."`)
