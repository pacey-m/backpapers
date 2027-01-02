# Genetic-Programming Technical Rules on Grain Futures (`gp-grain-futures-roberts-2003`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: TECHNICAL ANALYSIS IN COMMODITY MARKETS: RISK, RETURNS, AND VALUE (Matthew C. Roberts, Roberts, Matthew C., 2003). https://doi.org/10.22004/ag.econ.18974
- Found by: openalex (`doi:10.22004/ag.econ.18974`); text used: full text (https://ageconsearch.umn.edu/record/18974/files/cp03ro01.pdf), read in memory, references and proofs removed (2,949 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's strategy is a set of unpublished rules evolved by genetic programming on the raw price levels, volume and open interest of individual grain contract months. We lack open interest and fixed-maturity contract histories, and the search is not specified well enough (no generation limit or stopping criterion) to rebuild the same signal.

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
      `python -m pipeline review gp-grain-futures-roberts-2003 --match yes` (or `--match no --note "..."`)
