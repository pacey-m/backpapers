# Timing Stock Markets with the World Capital-to-Output Ratio (`world-capital-output-timing-cooper-2013`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: The World Business Cycle and Expected Returns (Ilan Cooper, Richard Priestley, 2013). https://doi.org/10.1093/rof/rfs014
- Found by: openalex (`doi:10.1093/rof/rfs014`); text used: full text (https://en-coller.tau.ac.il/sites/coller-english.tau.ac.il/files/RP_234_Cooper.pdf), read in memory, references and proofs removed (10,629 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states a trading strategy: a mean-variance investor times each country's stock market with a forecast based on the world capital-to-output ratio. That signal needs OECD capital stock and real-time vintage GDP data, which prices cannot supply.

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
      `python -m pipeline review world-capital-output-timing-cooper-2013 --match yes` (or `--match no --note "..."`)
