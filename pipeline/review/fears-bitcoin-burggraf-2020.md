# FEARS Search-Sentiment Timing of Bitcoin (`fears-bitcoin-burggraf-2020`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Do FEARS drive Bitcoin? (Tobias Burggraf, Toan Luu Duc Huynh, Markus Rudolf, Mei Wang, 2020). https://doi.org/10.1108/rbf-11-2019-0161
- Found by: openalex (`doi:10.1108/rbf-11-2019-0161`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a FEARS index built from Google search volumes for terms such as 'bankruptcy' and 'unemployment'. Search data is not a Yahoo price series, and no daily price series can stand in for it.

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
      `python -m pipeline review fears-bitcoin-burggraf-2020 --match yes` (or `--match no --note "..."`)
