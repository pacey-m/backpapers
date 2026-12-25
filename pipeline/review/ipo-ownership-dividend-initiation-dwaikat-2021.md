# IPO Ownership Structure and Dividend Initiation (Malaysia) (`ipo-ownership-dividend-initiation-dwaikat-2021`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: The Effect of Ownership Structure of Initial Public Offerings (IPOs) on Dividend Initiation: A Case Study in Malaysia (Nizar Dwaikat, Abdelbaset Queiri, Ihab Qubbaj, 2021). https://doi.org/10.13106/jafeb.2021.vol8.no4.0317
- Found by: openalex (`doi:10.13106/jafeb.2021.vol8.no4.0317`); text used: open-access PDF (https://zenodo.org/record/4729235/files/The%20Effect%20of%20Ownership%20Structure%20of%20Initial%20Public%20Offerings%20%28IPOs%29.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a cross-sectional logit study of Malaysian IPO firms' dividend initiation, with signals built from annual-report ownership data and accounting variables. It describes no trading strategy, and its signals cannot be derived from free daily prices.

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
      `python -m pipeline review ipo-ownership-dividend-initiation-dwaikat-2021 --match yes` (or `--match no --note "..."`)
