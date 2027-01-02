# Nordic-German Electricity Futures Pairs Trade (`nordic-german-power-spread-ewald-2022`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Riding the Nordic German Power-Spread: The Einar Aas Experiment (Christian‐Oliver Ewald, Erik Haugom, Gudbrand Lien, Pengcheng Song, Ståle Størdal, 2022). https://doi.org/10.5547/01956574.43.5.cewa
- Found by: openalex (`doi:10.5547/01956574.43.5.cewa`); text used: full text (https://eprints.gla.ac.uk/247123/1/247123.pdf), read in memory, references and proofs removed (3,498 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and tests a pairs trading strategy between Nordic and German electricity futures, and neither market is in our data. Moving the rule to other futures or stand-in instruments would be a different strategy.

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
      `python -m pipeline review nordic-german-power-spread-ewald-2022 --match yes` (or `--match no --note "..."`)
