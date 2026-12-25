# Short-Sale Constrained Stocks: High Short Interest and Low Institutional Ownership (`shortio-asquith-2005`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Short interest, institutional ownership, and stock returns (Paul Asquith, Parag A. Pathak, Jay R. Ritter, 2005). https://doi.org/10.1016/j.jfineco.2005.01.001
- Found by: openalex (`doi:10.1016/j.jfineco.2005.01.001`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal depends on each stock's short interest and institutional ownership. Neither is contained in, or can be reasonably approximated from, daily prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review shortio-asquith-2005 --match yes` (or `--match no --note "..."`)
