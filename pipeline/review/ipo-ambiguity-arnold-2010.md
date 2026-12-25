# Ambiguous Risk Disclosures and IPO Returns (`ipo-ambiguity-arnold-2010`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: The Effects of Ambiguous Information on Initial and Subsequent IPO Returns (Tom M. Arnold, Raymond P. H. Fishe, David S. North, 2010). https://doi.org/10.1111/j.1755-053x.2010.01120.x
- Found by: openalex (`doi:10.1111/j.1755-053x.2010.01120.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is a ratio of soft to hard wording in IPO prospectus risk-factor disclosures, which requires filing text and an IPO event database. Daily prices offer no reasonable substitute for it.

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
      `python -m pipeline review ipo-ambiguity-arnold-2010 --match yes` (or `--match no --note "..."`)
