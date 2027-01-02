# Month-of-the-Year Effect in Ukrainian UX Index Futures (`month-of-year-caporale-2017`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Calendar anomalies in the Ukrainian stock market (Guglielmo Maria Caporale, Alex Plastun, 2017). https://doi.org/10.21511/imfi.14(1).2017.11
- Found by: openalex (`doi:10.21511/imfi.14(1).2017.11`); text used: full text (http://bura.brunel.ac.uk/bitstream/2438/14477/1/FullText.pdf), read in memory, references and proofs removed (5,170 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and simulates calendar trading rules, but only on Ukrainian instruments (UX index futures and the PFTS index). We have no prices for them and no stand-in that holds the same thing.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.22, annual vol: None
- Where: Table 5, p. 107: trading simulation of the month-of-the-year rule on UX futures (17 trades), average annual financial result of 22%. No Sharpe ratio or volatility is reported.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review month-of-year-caporale-2017 --match yes` (or `--match no --note "..."`)
