# Hourly Moving-Average Crossover on Crude Oil Futures (`ma-crossover-crude-arnal-2015`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Risks and Rewards of Trading Futures (Alexander F. Arnal, Ethan Andrew Patrick, 2015). https://digitalcommons.wpi.edu/mqp-all/1423
- Found by: openalex (`title:risks and rewards of trading futures`); text used: full text (http://digital.wpi.edu/downloads/pn89d812k), read in memory, references and proofs removed (11,515 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests three systems on hourly bars of nearly round-the-clock futures, but the engine has only daily futures settlements. It also does not publish the optimised parameters that define the signals.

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
      `python -m pipeline review ma-crossover-crude-arnal-2015 --match yes` (or `--match no --note "..."`)
