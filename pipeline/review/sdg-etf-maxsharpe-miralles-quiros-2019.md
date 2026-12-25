# Rolling Maximum-Sharpe Portfolio of Stocks, Bonds and Sustainability ETFs (`sdg-etf-maxsharpe-miralles-quiros-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Diversification benefits of using exchange‐traded funds in compliance to the sustainable development goals (José Luís Miralles Quirós, María del Mar Miralles Quirós, José Manuel Nogueira, 2019). https://doi.org/10.1002/bse.2253
- Found by: openalex (`doi:10.1002/bse.2253`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes adding sustainability-themed ETFs to a stock-bond portfolio with weights from rolling-window return and risk estimates, which daily ETF prices can test. The exact funds and the four weighting schemes are not given, so this is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
There are at most 127 subsets, so enumerate them with itertools-style bit masks (plain Python loops; only numpy, pandas and math are needed). Use np.linalg.solve and skip a subset if it raises LinAlgError. Drop rows with any missing price before computing returns, then take the last 252. Set weights below 1e-8 to zero. Return all-zero weights when history is insufficient.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sdg-etf-maxsharpe-miralles-quiros-2019 --match yes` (or `--match no --note "..."`)
