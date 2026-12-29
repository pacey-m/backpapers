# Earnings Drift After Friday Filings (Long-Short Surprise Deciles) (`inattention-earnings-drift-irismetov-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Investor Inattention and Earnings Announcements, 2010–2025 (Sardor Irismetov, Mirjalol Umarov, 2026). https://doi.org/10.5281/zenodo.24591741
- Found by: openalex (`doi:10.5281/zenodo.24591741`); text used: full text (https://zenodo.org/records/24591742/files/Investor%20Inattention%20and%20Earnings%20Announcements%202010-2025%20(1).pdf), read in memory, references and proofs removed (1,927 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's trade is a long-short portfolio sorted on earnings surprises, built from XBRL earnings per share and dated by SEC 8-K acceptance timestamps. Our data holds neither, and replacing the surprise with a price-based signal would test a different strategy.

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
      `python -m pipeline review inattention-earnings-drift-irismetov-2026 --match yes` (or `--match no --note "..."`)
