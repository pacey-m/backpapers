# Lumber Futures Timing with a Markov-Switching EGARCH Volatility Regime (`lumber-msgarch-delatorretorres-2024`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: An EM/MCMC Markov-Switching GARCH Behavioral Algorithm for Random-Length Lumber Futures Trading (Oscar Valdemar De la Torre-Torres, José Álvarez‐García, María de la Cruz del Río‐Rama, 2024). https://doi.org/10.3390/math12030485
- Found by: openalex (`doi:10.3390/math12030485`); text used: full text (https://www.mdpi.com/2227-7390/12/3/485/pdf?version=1706884724), read in memory, references and proofs removed (11,146 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and tests a weekly timing rule on CME random-length lumber futures. Lumber is not among the engine's futures markets, and no stand-in holds the same thing.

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
      `python -m pipeline review lumber-msgarch-delatorretorres-2024 --match yes` (or `--match no --note "..."`)
