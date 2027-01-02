# Turn-of-the-Year Holding Window on Ukraine's PFTS Index (`turn-of-year-pfts-caporale-2017`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Calendar anomalies in the Ukrainian stock market (Guglielmo Maria Caporale, Alex Plastun, 2017). https://doi.org/10.21511/imfi.14(1).2017.11
- Found by: openalex (`doi:10.21511/imfi.14(1).2017.11#turn-of-the-year-effect-on-the-pfts-index`); text used: full text (http://bura.brunel.ac.uk/bitstream/2438/14477/1/FullText.pdf), read in memory, references and proofs removed (5,170 characters)
- One of several strategies in this paper: Turn-of-the-year effect on the PFTS index: Buy the Ukrainian PFTS index in the last week of December and sell after the first two weeks of January, in cash otherwise. The authors simulate one trade a year.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors define and simulate a turn-of-the-year trade on Ukraine's PFTS index, but the engine has no data for that index or for any instrument holding the Ukrainian stock market. It differs from the main entry in both signal window and instrument, but moving it to another market would not be a copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.057, annual vol: None
- Where: Table 7, p. 108: turn-of-the-year trading simulation on the PFTS index, 14 trades, 86% successful, average annual result 5.7%. The table labels the instrument 'UX Futures' although the text and caption refer to PFTS, and its 100% overall result does not match the 1,093 UAH profit on a 1,000 UAH stake. No Sharpe ratio is reported.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review turn-of-year-pfts-caporale-2017 --match yes` (or `--match no --note "..."`)
