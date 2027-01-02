# Contrarian Trading of Livestock Futures after USDA Hogs and Pigs Reports (`hogs-report-contrarian-colling-1991`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: THE REACTION OF LIVESTOCK FUTURES PRICES TO NEW INFORMATION (Phil L. Colling, Scott H. Irwin, Carl Zulauf, 1991). https://doi.org/10.22004/ag.econ.271203
- Found by: openalex (`doi:10.22004/ag.econ.271203`); text used: full text (https://ageconsearch.umn.edu/record/271203/files/aaea-1991-050.pdf), read in memory, references and proofs removed (3,905 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests a contrarian trade on livestock futures whose direction comes from how USDA Hogs and Pigs figures differ from analysts' pre-release survey expectations. We have neither the survey nor the report figures, and a price-based substitute would be a different strategy.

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
      `python -m pipeline review hogs-report-contrarian-colling-1991 --match yes` (or `--match no --note "..."`)
