# Pension Policy Mix with Tolerance-Band Rebalancing (`taa-bands-louton-2015`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Tactical asset allocation for US pension investors: How tactical should the plan be? (David A. Louton, Joseph McCarthy, Stephen Rush, Hakan Saraoğlu, Ognjen Sosa, 2015). https://doi.org/10.1057/jam.2015.26
- Found by: openalex (`doi:10.1057/jam.2015.26`); text used: abstract only (open-access PDF: GET https://link.springer.com/content/pdf/10.1057/jam.2015.26.pdf failed: HTTP Error 503: Backend is unhealthy)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a pension policy mix managed with tactical bands and rebalancing rules, which daily ETF prices can test. It gives no signal for the tactical shifts, so only the band-rebalanced policy portfolio is built, with assumed weights and bands.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last session of each month present in the price history as the month-end; the history ends on the decision date, which is itself a month-end. The anchor is the last month-end in December of an earlier calendar year than the decision date; for a December decision, trade to the policy weights without simulating. A breach is strictly greater than the band (use a tolerance of about 1e-9). Resets inside the simulation before the decision date only affect the simulated path and need no trade on the current date. Return 'no change' on non-reset months when positions are already held.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review taa-bands-louton-2015 --match yes` (or `--match no --note "..."`)
