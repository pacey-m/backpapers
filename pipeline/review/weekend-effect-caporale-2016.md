# Friday Effect in Ukrainian UX Index Futures (`weekend-effect-caporale-2016`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: The weekend effect: an exploitable anomaly in the Ukrainian stock market? (Guglielmo Maria Caporale, Luis Alberiko Gil-Alana, Alex Plastun, 2016). https://doi.org/10.1108/jes-09-2015-0167
- Found by: openalex (`doi:10.1108/jes-09-2015-0167`); text used: full text (https://essuir.sumdu.edu.ua/bitstream/123456789/50911/4/Plastun_The_weekend_effect.pdf), read in memory, references and proofs removed (3,641 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and tests its own Friday trading rule, but only on UX index futures of the Ukrainian Exchange, and we have no data for that market. The engine's rules do not allow moving the rule to another country's market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.26, annual vol: None
- Where: Table 5, 'Friday close' strategy, 2010-2014: annual financial result 26.0% on a 500 UAH deposit trading one contract, before transaction costs (discussion paper version, DIW 1458). No Sharpe ratio is reported.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekend-effect-caporale-2016 --match yes` (or `--match no --note "..."`)
