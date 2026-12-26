# Global Tactical Asset Allocation Overlay (Value and Momentum) (`tax-aware-gtaa-aked-2018`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Tactical and Tax Aware GTAA (Michael Aked, Robert D. mname Arnott, Paul Bouchey, Tianchuan Li, Omid Shakernia, 2018). https://doi.org/10.3905/jpm.2018.45.2.023
- Found by: openalex (`doi:10.3905/jpm.2018.45.2.023`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core idea, global tactical asset allocation, can be tested pre-tax with liquid asset-class ETFs using standard price-based value and momentum signals. The abstract gives no signal details and the tax-management layer cannot be modelled, so this is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by taking the last available close in each calendar month of the history passed in, with the decision date as the current month-end. At least 31 month-end values are needed (t-30 to t), about 650 sessions, which is within the 700-session window. Use average ranks for ties. Scale by dividing the demeaned scores by the sum of their positive values and multiplying by 0.5. Return 0 for any ETF not ranked.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tax-aware-gtaa-aked-2018 --match yes` (or `--match no --note "..."`)
