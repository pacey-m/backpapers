# Sukuk Hedged with Emerging-Market Government Bonds (`sukuk-hedge-samitas-2022`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The connectedness between Sukuk and conventional bond markets and the implications for investors (Aristeidis Samitas, Spyros Papathanasiou, Drosos Koutsokostas, 2022). https://doi.org/10.1108/imefm-04-2020-0161
- Found by: openalex (`doi:10.1108/imefm-04-2020-0161`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper reports optimal hedge ratios for pairing Sukuk with conventional bonds, which can be tested with a Sukuk ETF hedged by a short emerging-market bond ETF. It is a loose proxy built from the abstract, but the hedged position is computable from daily prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
SPSK history starts in late December 2019: drop dates where either price is missing before computing returns, and return zero weights until 60 joint returns exist. Gross exposure is at most 2 because h is clipped to [-1, 1].

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sukuk-hedge-samitas-2022 --match yes` (or `--match no --note "..."`)
