# Fundamentals-Adjusted Currency Value (Macro Residual Long-Short) (`fundamentals-adjusted-currency-value-menkhoff-2017`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Currency Value (Lukas Menkhoff, Lucio Sarno, Maik Schmeling, Andreas Schrimpf, 2017). https://doi.org/10.1093/rfs/hhw067
- Found by: openalex (`doi:10.1093/rfs/hhw067#fundamentals-adjusted-currency-value`); text used: full text (https://openaccess.city.ac.uk/id/eprint/14851/13/FXVALUE_Rev3_cepr.pdf), read in memory, references and proofs removed (7,533 characters)
- One of several strategies in this paper: Fundamentals-adjusted currency value: Each quarter, regress 5-year real-exchange-rate changes across currencies on GDP per capita, export quality, net foreign assets and output gaps (or their expected values), and hold rank or linear long-short weights on the residual. This is the paper's headline strategy across 22 exchange rates against the dollar, and it needs consumer price and macro data.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and tests this portfolio, but the signal needs CPI, real GDP per capita, export quality, net foreign assets and output gaps by country, which the engine does not have. Dropping these would leave a near-copy of the five-year value entry already in the library, so no substitute is built.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.9, annual return: 0.0467, annual vol: 0.0519
- Where: Table 5, Panel D (expected fundamentals from a panel VAR), rank portfolios, residual signal column; 1976Q1-2013Q4 at most, quarterly, with no trading costs mentioned.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fundamentals-adjusted-currency-value-menkhoff-2017 --match yes` (or `--match no --note "..."`)
