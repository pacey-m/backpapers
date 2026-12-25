# Biotech Stocks Around Infectious Disease Outbreaks (`outbreak-biotech-wang-2013`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: AN INVESTOR'S PERSPECTIVE ON INFECTIOUS DISEASES AND THEIR INFLUENCE ON MARKET BEHAVIOR (Yi‐Hsien Wang, Fu-Ju Yang, Li-Je Chen, 2013). https://doi.org/10.3846/16111699.2012.711360
- Found by: openalex (`doi:10.3846/16111699.2012.711360`); text used: open-access PDF (https://journals.vilniustech.lt/index.php/JBEM/article/download/3766/3176), read in memory, references and proofs removed (9,772 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's event study implies a trade in biotech stocks around infectious-disease outbreaks, but the trigger is the date of the first confirmed death from each disease. That is news data that no daily price series provides, even approximately.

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
      `python -m pipeline review outbreak-biotech-wang-2013 --match yes` (or `--match no --note "..."`)
