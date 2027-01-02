# Seasonal Peak-and-Trough Trading of Processing Spreads (`seasonal-crush-spreads-cole-1999`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: A Calendar Spread Trading Simulation of Seasonal Processing Spreads (Christine A. Cole, Terry L. Kastens, Frederick A. Hampel, 1999). https://doi.org/10.22004/ag.econ.285759
- Found by: openalex (`doi:10.22004/ag.econ.285759`); text used: full text (https://ageconsearch.umn.edu/nanna/record/285759/files/confp14-99.pdf?withWatermark=0&withMetadata=0&registerDownload=1&version=1), read in memory, references and proofs removed (1,506 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests a seasonal trade on processing spreads, but its signal is the dollar level of each margin built from actual futures prices. Our futures series are back-adjusted, so their levels cannot be combined into these margins.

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
      `python -m pipeline review seasonal-crush-spreads-cole-1999 --match yes` (or `--match no --note "..."`)
