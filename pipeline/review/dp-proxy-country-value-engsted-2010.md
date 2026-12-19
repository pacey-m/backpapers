# Dividend-Yield Proxy Value Spread across Country ETFs (`dp-proxy-country-value-engsted-2010`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: The dividend–price ratio does predict dividend growth: International evidence (Tom Engsted, Thomas Quistgaard Pedersen, 2010). https://doi.org/10.1016/j.jempfin.2010.01.003
- Found by: openalex (`doi:10.1016/j.jempfin.2010.01.003`); text used: abstract only (open-access PDF: HTTP 403 for https://linkinghub.elsevier.com/science/article/pii/S0927539810000113)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is about dividend-price ratio predictability, and only the abstract is available. Dividend data is not in the engine, so I test a price-only proxy: a cross-sectional valuation signal on developed-market country ETFs. Confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 500 closes including today for the mean. The weights are fixed at +/-0.25. If ranks tie, break ties by ticker order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dp-proxy-country-value-engsted-2010 --match yes` (or `--match no --note "..."`)
