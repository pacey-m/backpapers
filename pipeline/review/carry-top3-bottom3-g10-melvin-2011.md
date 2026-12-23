# G10 FX Carry: Long Top 3 / Short Bottom 3 Yielders (`carry-top3-bottom3-g10-melvin-2011`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Active Currency Investing and PerformanceBenchmarks (Michael T. Melvin, Duncan D. Shand, 2011). https://doi.org/10.3905/jpm.2011.37.2.046
- Found by: openalex (`doi:10.3905/jpm.2011.37.2.046#g10-fx-carry-top3-bottom3`); text used: open-access PDF (https://www.cesifo.org/DocDL/cesifo1_wp3052.pdf), read in memory
- One of several strategies in this paper: G10 FX carry top3/bottom3: Each month, rank the ten G10 currencies by short-term interest rate (using the engine's pair interest-rate differences). Go long the 3 highest-yielding and short the 3 lowest-yielding currencies against USD, with equal weights. This is the paper's carry factor.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's carry factor (long the 3 highest-yielding and short the 3 lowest-yielding G10 currencies, monthly) can be built directly from G10 currency pairs and the engine's interest-rate differences. This is a different signal from the paper's momentum entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end: build a dict of currency rate versus USD from each pair's rate difference (sign flipped for USD_CCY pairs; USD = 0). Sort descending, breaking ties by currency order for determinism. Long weights apply to the top 3 and short weights to the bottom 3. Map to pair weights as described in the rules. If rate data is missing for a currency, skip that date and return no change.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review carry-top3-bottom3-g10-melvin-2011 --match yes` (or `--match no --note "..."`)
