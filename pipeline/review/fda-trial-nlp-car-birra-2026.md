# Post-Announcement Drift in Mid-Cap Biotech after Hard-to-Read FDA Clinical Trial News (`fda-trial-nlp-car-birra-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Natural Language Processing of FDA Clinical Trial Announcements: Measuring Information Asymmetry and Abnormal Stock Returns in Mid-Cap Biotech (2018–2025) (Ishant Birra, 2026). https://doi.org/10.5281/zenodo.25470197
- Found by: openalex (`doi:10.5281/zenodo.25470197`); text used: full text (https://zenodo.org/records/25470198/files/Natural%20Language%20Processing%20of%20FDA%20Clinical%20Trial%20Announcements%20-%20ishant%20.pdf), read in memory, references and proofs removed (3,011 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The closest thing to a trade is a high-opacity minus low-opacity spread in post-announcement drift, and its signal needs the text of SEC filings and press releases, which our data does not hold. The paper is also a research protocol with no empirical results and no fully specified trading rule.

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
      `python -m pipeline review fda-trial-nlp-car-birra-2026 --match yes` (or `--match no --note "..."`)
