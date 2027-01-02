# Halloween Effect on the Ukrainian PFTS Index (`halloween-pfts-caporale-2017`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Calendar anomalies in the Ukrainian stock market (Guglielmo Maria Caporale, Alex Plastun, 2017). https://doi.org/10.21511/imfi.14(1).2017.11
- Found by: openalex (`doi:10.21511/imfi.14(1).2017.11#halloween-effect-on-the-pfts-index`); text used: full text (http://bura.brunel.ac.uk/bitstream/2438/14477/1/FullText.pdf), read in memory, references and proofs removed (5,170 characters)
- One of several strategies in this paper: Halloween effect on the PFTS index: Hold the Ukrainian PFTS index long from November until May and stay in cash for the rest of the year. The authors simulate it but find the trade profits not statistically significant.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors state and simulate a Halloween trade on Ukraine's PFTS index, but we have no price data for that index or any instrument that holds it. The rule is not moved to another market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.34, annual vol: None
- Where: Table 9, p. 108: trading simulation of the Halloween effect on the PFTS index, average annual financial result of 34%; no Sharpe ratio is given. The table labels the instrument 'UX Futures' and its success rate (64%) does not match 5 winners out of 14 trades, so the figures should be treated with caution.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review halloween-pfts-caporale-2017 --match yes` (or `--match no --note "..."`)
